from fastapi import APIRouter, HTTPException, status, Body, File, UploadFile
from typing import Optional
from pydantic import BaseModel
import time
import socketio
import io

from ..services.llm_service import llm_service
from ..services.markdown_service import markdown_service

# Get Socket.IO instance from main app - this will be imported after initialization
sio = None

def set_socketio_instance(socketio_server):
    global sio
    sio = socketio_server

async def broadcast_generation_status(status: str, progress: int = 0):
    """Broadcast generation status to all connected Socket.IO clients"""
    message = {
        "type": "generation_update",
        "status": status,
        "progress": progress,
        "timestamp": time.time()
    }
    
    try:
        if sio:
            await sio.emit('generation_update', message)
            print(f"Broadcasting via Socket.IO: {message}")
        else:
            print(f"Socket.IO not available, status: {message}")
    except Exception as e:
        print(f"Error broadcasting status: {e}")

router = APIRouter(prefix="/api/ai", tags=["ai"])

class GenerateRequest(BaseModel):
    prompt: Optional[str] = None
    content: Optional[str] = None
    tone: str = "professional"
    detail_level: str = "comprehensive"

@router.post("/generate")
async def generate_blueprint(request: GenerateRequest):
    """
    Generate blueprint using AI from user prompt or content
    """
    # Validate input - either prompt or content must be provided
    if not request.prompt and not request.content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either prompt or document content must be provided"
        )
    
    # Validate prompt length if provided
    if request.prompt and len(request.prompt.strip()) < 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Prompt must be at least 10 characters long"
        )
    
    # Validate content length if provided
    if request.content and len(request.content.strip()) < 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Document content must be at least 10 characters long"
        )
    
    try:
        # Broadcast generation started
        await broadcast_generation_status("processing", 0)
        
        # Generate blueprint using combined prompt and document context
        combined_parts = []
        if request.prompt:
            combined_parts.append(f"User Prompt:\n{request.prompt.strip()}")
        if request.content:
            combined_parts.append(f"Document Context:\n{request.content.strip()}")
        
        input_text = "\n\n".join(combined_parts)
        document_content = request.content if request.content else None
        result = await llm_service.generate_blueprint(
            prompt=input_text,
            document_content=document_content,
            tone=request.tone,
            detail_level=request.detail_level
        )
        
        # Broadcast generation completed
        await broadcast_generation_status("completed", 100)
        
        if not result["success"]:
            # Broadcast generation failed
            await broadcast_generation_status("failed", 0)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"AI generation failed: {result.get('error', 'Unknown error')}"
            )
        
        # Validate generated content
        validation = markdown_service.validate_markdown(result["content"])
        
        return {
            "success": True,
            "content": result["content"],
            "metadata": result["metadata"],
            "validation": validation,
            "generated_at": time.time()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unexpected error: {str(e)}"
        )

@router.post("/upload-document")
async def upload_document(file: UploadFile = File(...)):
    """
    Upload and extract content from document files
    """
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No file provided"
            )
        
        # Check file size
        file_content = await file.read()
        if len(file_content) > 50 * 1024 * 1024:  # 50MB
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File too large. Maximum size is 50MB."
            )
        
        # Extract text based on file type
        extracted_text = ""
        file_extension = file.filename.split('.')[-1].lower()
        
        if file_extension in ['txt', 'md', 'markdown']:
            # Text files
            try:
                extracted_text = file_content.decode('utf-8')
            except UnicodeDecodeError:
                extracted_text = file_content.decode('latin-1')
        
        elif file_extension == 'pdf':
            # PDF files
            try:
                import PyPDF2
                pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
                for page in pdf_reader.pages:
                    extracted_text += page.extract_text() + "\n"
            except Exception as e:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"PDF processing failed: {str(e)}"
                )
        
        elif file_extension in ['doc', 'docx']:
            # Word documents
            try:
                import docx
                doc = docx.Document(io.BytesIO(file_content))
                extracted_text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            except Exception as e:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Word document processing failed: {str(e)}"
                )
        
        elif file_extension in ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp']:
            # Image files - use OCR or basic description
            extracted_text = f"Image file uploaded: {file.filename}\nType: {file_extension}\nSize: {len(file_content)} bytes"
        
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unsupported file type. Please upload text, markdown, PDF, Word documents, or images."
            )
        
        if not extracted_text.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No content could be extracted from the file"
            )
        
        return {
            "success": True,
            "filename": file.filename,
            "file_size": len(file_content),
            "file_type": file_extension,
            "extracted_text": extracted_text
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"File upload failed: {str(e)}"
        )

@router.post("/extract-content")
async def extract_content(text: str = Body(..., media_type="text/plain")):
    """
    Extract and structure content from raw text
    """
    if len(text.strip()) < 20:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Text must be at least 20 characters long"
        )
    
    try:
        # Use markdown service to extract structure
        metadata = markdown_service.extract_metadata(text)
        headings = markdown_service._extract_headings(text)
        validation = markdown_service.validate_markdown(text)
        
        # Auto-format if needed
        if not validation["valid"]:
            # Basic auto-formatting
            lines = text.split('\n')
            formatted_lines = []
            
            for line in lines:
                # Add spacing around headings
                if line.startswith('#'):
                    if formatted_lines and formatted_lines[-1].strip():
                        formatted_lines.append('')
                    formatted_lines.append(line)
                    formatted_lines.append('')
                else:
                    formatted_lines.append(line)
            
            formatted_text = '\n'.join(formatted_lines)
            validation = markdown_service.validate_markdown(formatted_text)
        else:
            formatted_text = text
        
        return {
            "success": True,
            "original_text": text,
            "formatted_text": formatted_text,
            "metadata": metadata,
            "structure": {
                "headings": headings,
                "has_toc": any(h["title"].lower() in ["table of contents", "toc"] for h in headings),
                "sections": [h["title"] for h in headings if h["level"] <= 2]
            },
            "validation": validation,
            "suggestions": validation["suggestions"]
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Content extraction failed: {str(e)}"
        )

