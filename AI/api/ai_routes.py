# import json
# import os
# from datetime import datetime
# from typing import Dict, Any, Optional
# from fastapi import APIRouter, HTTPException, Request
# from fastapi.responses import StreamingResponse
# from fastapi.exceptions import RequestValidationError
# from fastapi import status

# from AI.schemas.ai_schemas import (
#     QuestionRequest,
#     QuestionResponse,
#     SaveMetadataRequest,
#     ChatRequest,
#     GENERATE_HTML_SCHEMA,
#     PROJECT_STRUCTURE_SCHEMA
# )
# from AI.services.groq_service import GroqService
# from AI.services.helpers import build_feature_payload
# import os
# from datetime import datetime

# # Import assistant module
# from assistant.schemas.assistant_schemas import AssistantChatRequest, AssistantChatResponse
# from assistant.services.assistant_service import assistant_service
# from assistant.services.tts_service import tts_service

# router = APIRouter()

# # Initialize services
# groq_service = GroqService()


# def save_files_to_project(project_id: str, files_data: list, original_prompt: str = "", folder_name: Optional[str] = None):
#     """Save generated files directly to static projects folder with metadata"""
#     try:
#         print(f"DEBUG: Saving {len(files_data)} files for project: {project_id}")
        
#         # Use provided folder_name or fallback to time-based naming
#         if folder_name:
#             project_name = folder_name
#             print(f"DEBUG: Using provided folder_name: {folder_name}")
#         else:
#             project_name = f"{datetime.now().strftime('%H_%M')}_{project_id}"
#             print(f"DEBUG: No folder_name provided, using time-based: {project_name}")
        
#         project_path = os.path.join("static", "projects", project_name)
#         os.makedirs(project_path, exist_ok=True)
#         print(f"DEBUG: Created/Using project folder: {project_path}")
        
#         # Prepare file metadata
#         file_metadata = []
        
#         # Save each file
#         for file_info in files_data:
#             file_path = os.path.join(project_path, file_info['name'])
#             with open(file_path, 'w', encoding='utf-8') as f:
#                 f.write(file_info['content'])
#             print(f"DEBUG: Saved file: {file_path}")
            
#             # Add to metadata
#             file_metadata.append({
#                 "name": file_info['name'],
#                 "type": file_info.get('type', 'unknown'),
#                 "size": len(file_info['content'])
#             })
        
#         # Create metadata.json
#         metadata = {
#             "project_id": project_id,
#             "project_name": project_name,
#             "project_path": project_path,
#             "created_at": datetime.now().isoformat(),
#             "original_prompt": original_prompt,
#             "files": file_metadata,
#             "change_history": []
#         }
        
#         metadata_path = os.path.join(project_path, "metadata.json")
#         with open(metadata_path, 'w', encoding='utf-8') as f:
#             json.dump(metadata, f, indent=2, ensure_ascii=False)
#         print(f"DEBUG: Created metadata file: {metadata_path}")
        
#         print(f"DEBUG: Successfully saved all files to {project_path}")
#         return {
#             "status": True, 
#             "project_path": project_path, 
#             "project_name": project_name,
#             "metadata": metadata
#         }
#     except Exception as e:
#         print(f"DEBUG: Save error: {e}")
#         return {"status": False, "error": str(e)}

# # Data directory
# DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "data"))
# os.makedirs(DATA_DIR, exist_ok=True)


# @router.get("/")
# async def ai_root():
#     """AI router root endpoint"""
#     return {"message": "AI Router is working", "endpoints": ["/assistant/test", "/assistant/chat"]}


# @router.post("/generate-questions", response_model=QuestionResponse)
# async def generate_questions(request: QuestionRequest):
#     """Generate dynamic questions based on the user's prompt using Groq AI."""
#     try:
#         response = await groq_service.generate_questions(request.prompt)
        
#         questions = []
#         keyword = None
#         category = None
        
#         if isinstance(response, dict):
#             questions = response.get("questions", [])
#             for question in questions:
#                 if "answer" not in question:
#                     question["answer"] = None
#             keyword = response.get("keyword")
#             category = response.get("category")
        
#         return {
#             "questions": questions,
#             "keyword": keyword,
#             "category": category
#         }
        
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))


# @router.post("/api/save-metadata")
# async def save_metadata(payload: SaveMetadataRequest) -> Dict[str, Any]:
#     """Save website metadata to file system."""
#     if not payload.features:
#         raise HTTPException(status_code=400, detail="At least one feature must be provided")

#     metadata_id = f"metadata-{datetime.utcnow().strftime('%Y%m%d%H%M%S%f')}"
#     file_path = os.path.join(DATA_DIR, f"{metadata_id}.json")

#     feature_records = build_feature_payload(payload.features)
    
#     website_info_dict = payload.website_info.dict()
#     if not isinstance(website_info_dict.get('questions_answers'), dict):
#         website_info_dict['questions_answers'] = {}

#     record = {
#         "metadata_id": metadata_id,
#         "generated_at": datetime.utcnow().isoformat() + "Z",
#         "prompt": payload.prompt,
#         "analysis": payload.analysis,
#         "website_info": website_info_dict,
#         "theme": payload.theme or {},
#         "features": feature_records,
#         "user_inputs": payload.user_inputs,
#         "interactions": payload.interactions or []
#     }

#     with open(file_path, "w", encoding="utf-8") as fp:
#         json.dump(record, fp, indent=2, ensure_ascii=False)

#     return {
#         "message": "Metadata saved successfully",
#         "metadata_id": metadata_id,
#         "file_path": file_path
#     }


# @router.post("/chat")
# async def chat(payload: ChatRequest, http_request: Request):
#     """Generate website code using Gemini AI with streaming response."""
#     prompt = payload.prompt
    
#     # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#     # 🔥 METADATA INTEGRATION: Load Q&A data to personalize website generation
#     # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#     enhanced_prompt = prompt
#     metadata_loaded = False
    
#     if payload.metadata_id:
#         try:
#             metadata_path = os.path.join(DATA_DIR, f"{payload.metadata_id}.json")
#             if os.path.exists(metadata_path):
#                 print(f"📂 Loading metadata from: {metadata_path}")
#                 with open(metadata_path, 'r', encoding='utf-8') as f:
#                     metadata = json.load(f)
                
#                 # Build enhanced prompt with Q&A data
#                 from AI.services.helpers import build_enhanced_prompt
#                 enhanced_prompt = build_enhanced_prompt(prompt, metadata)
#                 metadata_loaded = True
                
#                 print(f"✅ Enhanced prompt created!")
#                 print(f"📊 Prompt length: {len(enhanced_prompt)} chars")
#                 print(f"📝 Preview:\n{enhanced_prompt[:600]}...")
#             else:
#                 print(f"⚠️ Metadata file not found: {metadata_path}")
#         except Exception as e:
#             print(f"⚠️ Error loading metadata: {e}")
#             import traceback
#             traceback.print_exc()
    
#     # Detect multi-file request
#     lowered_prompt = enhanced_prompt.lower()
#     is_multi_file_request = any(trigger in lowered_prompt for trigger in [
#         'multi-file', 'multi file', 'multiple files', 'folder structure'
#     ])
    
#     # Collect generated files for saving
#     generated_files = []
    
#     async def event_generator():
#         if not groq_service.enabled:
#             error_msg = "Groq API key not configured. Set GROQ_API_KEY in your environment."
#             yield f"data: {json.dumps({'type': 'error', 'error': error_msg, 'success': False})}\n\n"
#             return
        
#         try:
#             # Show appropriate status message
#             if metadata_loaded:
#                 yield f"data: {json.dumps({'type': 'status', 'message': '🎨 Generating personalized website with your preferences...', 'stage': 'init'})}\n\n"
#             else:
#                 yield f"data: {json.dumps({'type': 'status', 'message': 'Thinking...', 'stage': 'init'})}\n\n"
            
#             # Generate website code with enhanced prompt
#             if is_multi_file_request:
#                 yield f"data: {json.dumps({'type': 'status', 'message': 'Generating multi-file project...', 'stage': 'generating'})}\n\n"
#                 response_data = await groq_service.generate_website(enhanced_prompt, True, PROJECT_STRUCTURE_SCHEMA)
                
#                 # Ensure response_data is a dict
#                 if isinstance(response_data, dict) and "files" in response_data:
#                     for file in response_data["files"]:
#                         file_info = {'name': file['path'], 'content': file['content'], 'type': file['type']}
#                         generated_files.append(file_info)
#                         yield f"data: {json.dumps({'type': 'file', 'file': {'name': file['path'], 'content': file['content'], 'type': file['type']}})}\n\n"
            
#             else:
#                 yield f"data: {json.dumps({'type': 'status', 'message': 'Generating HTML, CSS, and JavaScript...', 'stage': 'generating'})}\n\n"
#                 response_data = await groq_service.generate_website(enhanced_prompt, False, GENERATE_HTML_SCHEMA)
                
#                 # Ensure response_data is a dict
#                 if not isinstance(response_data, dict):
#                     raise Exception(f"Invalid response format from Gemini. Expected dict, got {type(response_data)}")
                
#                 if "pages" in response_data:
#                     for page in response_data["pages"]:
#                         filename = page.get("filename", "index.html")
#                         content = page.get("body", "")
#                         file_info = {'name': filename, 'content': content, 'type': 'html'}
#                         generated_files.append(file_info)
#                         yield f"data: {json.dumps({'type': 'file', 'file': {'name': filename, 'content': content, 'type': 'html'}})}\n\n"
                
#                 if "css" in response_data and response_data["css"]:
#                     file_info = {'name': 'styles.css', 'content': response_data['css'], 'type': 'css'}
#                     generated_files.append(file_info)
#                     yield f"data: {json.dumps({'type': 'file', 'file': {'name': 'styles.css', 'content': response_data['css'], 'type': 'css'}})}\n\n"
                    
#                 if "js" in response_data and response_data["js"]:
#                     file_info = {'name': 'script.js', 'content': response_data['js'], 'type': 'javascript'}
#                     generated_files.append(file_info)
#                     yield f"data: {json.dumps({'type': 'file', 'file': {'name': 'script.js', 'content': response_data['js'], 'type': 'javascript'}})}\n\n"
            
#             # Save files to static folder
#             if generated_files:
#                 # Use provided project_id or generate default
#                 project_id = payload.project_id or f"project_{datetime.now().strftime('%H%M%S')}"
#                 folder_name = payload.folder_name  # Extract folder_name from payload
                
#                 # If folder_name not provided, try to get it from database
#                 if not folder_name and project_id and project_id.isdigit():
#                     try:
#                         # Import database dependencies
#                         import sys
#                         sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'web_builder'))
#                         from app.db.session import SessionLocal
#                         from app.models.project import Project
                        
#                         db = SessionLocal()
#                         try:
#                             # Query project by ID
#                             project = db.query(Project).filter(Project.id == int(project_id)).first()
#                             if project and project.folder_path:
#                                 # Extract folder name from folder_path
#                                 folder_name = os.path.basename(project.folder_path)
#                                 print(f"DEBUG: Auto-loaded folder_name from database: {folder_name}")
#                         finally:
#                             db.close()
#                     except Exception as e:
#                         print(f"DEBUG: Could not load folder_name from database: {e}")
                
#                 print(f"DEBUG: About to save {len(generated_files)} files for project {project_id}")
#                 print(f"DEBUG: Folder name: {folder_name}")
#                 yield f"data: {json.dumps({'type': 'status', 'message': 'Saving files to project folder...', 'stage': 'saving'})}\n\n"
#                 save_result = save_files_to_project(project_id, generated_files, prompt, folder_name)
#                 print(f"DEBUG: Save result: {save_result}")
#                 if save_result.get('status'):
#                     yield f"data: {json.dumps({'type': 'save_success', 'message': 'Files saved successfully!', 'project_info': save_result})}\n\n"
#             else:
#                 print(f"DEBUG: No files to save. generated_files: {len(generated_files)}")
            
#             yield f"data: {json.dumps({'type': 'complete', 'response': response_data, 'isMultiFile': is_multi_file_request, 'success': True})}\n\n"
            
#         except Exception as e:
#             print(f"Error: {e}")
#             yield f"data: {json.dumps({'type': 'error', 'error': str(e), 'success': False})}\n\n"

#     return StreamingResponse(event_generator(), media_type="text/event-stream")


# @router.post("/edit-code")
# async def edit_code(request: dict):
#     """
#     Make targeted edits to existing code based on user instruction.
    
#     Example request:
#     {
#         "instruction": "change the submit button background color to red",
#         "current_code": "<button class='submit-btn'>Submit</button>",
#         "file_type": "html",
#         "context": {"selector": ".submit-btn"}
#     }
#     """
#     from AI.services.code_editor_service import code_editor_service
    
#     try:
#         instruction = request.get("instruction", "")
#         current_code = request.get("current_code", "")
#         file_type = request.get("file_type", "html")
#         context = request.get("context")
        
#         if not instruction or not current_code:
#             raise HTTPException(
#                 status_code=400,
#                 detail="Both 'instruction' and 'current_code' are required"
#             )
        
#         result = await code_editor_service.edit_code(
#             instruction=instruction,
#             current_code=current_code,
#             file_type=file_type,
#             context=context
#         )
        
#         return result
        
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))


# @router.get("/assistant/test")
# async def test_assistant():
#     """Test endpoint to verify assistant router is working"""
#     return {"message": "Assistant router is working", "status": "ok"}


# @router.post("/assistant/chat", response_model=AssistantChatResponse)
# async def assistant_chat(request: AssistantChatRequest):
#     """
#     WebDev Guide Assistant - Two-phase AI consultant for web development.
    
#     **Advisory Mode (Default):**
#     - Provides conversational advice and suggestions
#     - No code output, just guidance
    
#     **Implementation Mode:**
#     - Activated by trigger phrases: "apply it", "implement this", "change it", etc.
#     - Returns structured JSON with code changes
    
#     **Interaction Types:**
#     - text_to_text: Text input, text output (default)
#     - voice_to_text: Voice input, text output
#     - text_to_voice: Text input, voice output (with TTS)
#     - voice_to_voice: Voice input, voice output (with TTS)
    
#     Example Advisory Request:
#     {
#         "message": "What color should I use for my CTA button?",
#         "conversation_history": [],
#         "interaction_type": "text_to_text"
#     }
    
#     Example Implementation Request with Voice:
#     {
#         "message": "Apply the red color you suggested",
#         "conversation_history": [...],
#         "current_code": "<button class='cta'>Click</button>",
#         "interaction_type": "text_to_voice"
#     }
#     """
#     print(f"DEBUG: === Assistant Chat Endpoint Called ===")
#     print(f"DEBUG: Received assistant chat request: {request}")
#     print(f"DEBUG: Request type: {type(request)}")
#     print(f"DEBUG: Request message: {request.get_message()}")
#     print(f"DEBUG: *** INTERACTION TYPE: '{request.interaction_type}' ***")
#     print(f"DEBUG: Conversation history: {request.conversation_history}")
#     print(f"DEBUG: Raw request dict: {request.model_dump()}")
    
#     try:
#         print(f"DEBUG: Calling assistant_service.chat...")
#         response = await assistant_service.chat(request)
#         print(f"DEBUG: Service returned response: {response}")
#         print(f"DEBUG: Response type: {type(response)}")
#         print(f"DEBUG: Response dict: {response.model_dump()}")
        
#         # Check if we need to generate audio (text_to_voice or voice_to_voice)
#         needs_audio = request.interaction_type in ["text_to_voice", "voice_to_voice"]
#         print(f"DEBUG: *** NEEDS AUDIO: {needs_audio} (interaction_type='{request.interaction_type}') ***")
        
#         if needs_audio:
#             print(f"DEBUG: Generating audio for interaction type: {request.interaction_type}")
#             try:
#                 # Generate speech from the response text
#                 audio_data, audio_format = await tts_service.generate_speech(response.response)
                
#                 print(f"DEBUG: Audio generated successfully. Format: {audio_format}, Size: {len(audio_data)} bytes")
                
#                 # Create a new response object with audio data (Pydantic models are immutable)
#                 response = AssistantChatResponse(
#                     mode=response.mode,
#                     response=response.response,
#                     code_change=response.code_change,
#                     audio_data=audio_data,
#                     audio_format=audio_format,
#                     success=response.success,
#                     error=response.error
#                 )
                
#             except Exception as audio_error:
#                 print(f"DEBUG: Audio generation failed: {audio_error}")
#                 import traceback
#                 print(f"DEBUG: Audio error traceback: {traceback.format_exc()}")
#                 # Don't fail the entire request if audio generation fails
#                 # Create new response with error message
#                 response = AssistantChatResponse(
#                     mode=response.mode,
#                     response=response.response,
#                     code_change=response.code_change,
#                     audio_data=None,
#                     audio_format=None,
#                     success=response.success,
#                     error=f"Audio generation failed: {str(audio_error)}"
#                 )
        
#         return response
        
#     except Exception as e:
#         print(f"DEBUG: Exception in assistant_chat: {e}")
#         import traceback
#         print(f"DEBUG: Traceback: {traceback.format_exc()}")
#         raise HTTPException(status_code=500, detail=str(e))











import json
import os
from datetime import datetime
from typing import Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from fastapi.exceptions import RequestValidationError
from fastapi import status

from AI.schemas.ai_schemas import (
    QuestionRequest,
    QuestionResponse,
    SaveMetadataRequest,
    ChatRequest,
    GENERATE_HTML_SCHEMA,
    PROJECT_STRUCTURE_SCHEMA
)
from AI.services.groq_service import GroqService
from AI.services.helpers import build_feature_payload
import os
from datetime import datetime

# Import assistant module
from assistant.schemas.assistant_schemas import AssistantChatRequest, AssistantChatResponse
from assistant.services.assistant_service import assistant_service
from assistant.services.tts_service import tts_service

router = APIRouter()

# Initialize services
groq_service = GroqService()


def save_files_to_project(project_id: str, files_data: list, original_prompt: str = "", folder_name: Optional[str] = None):
    """Save generated files directly to static projects folder with metadata"""
    try:
        print(f"DEBUG: Saving {len(files_data)} files for project: {project_id}")
        
        # Use provided folder_name (which is the full folder path from DB) or fallback to time-based naming
        if folder_name:
            # Check if folder_name is already a full path (contains 'static' or is absolute)
            if os.path.isabs(folder_name) or 'static' in folder_name or '/' in folder_name or '\\' in folder_name:
                # It's already a full path from the database
                project_path = folder_name
                project_name = os.path.basename(folder_name)
                print(f"DEBUG: Using provided folder path from DB: {folder_name}")
            else:
                # It's just a folder name, append to static/projects
                project_name = folder_name
                project_path = os.path.join("static", "projects", project_name)
                print(f"DEBUG: Using provided folder_name: {folder_name}")
        else:
            project_name = f"{datetime.now().strftime('%H_%M')}_{project_id}"
            project_path = os.path.join("static", "projects", project_name)
            print(f"DEBUG: No folder_name provided, using time-based: {project_name}")
        
        os.makedirs(project_path, exist_ok=True)
        print(f"DEBUG: Created/Using project folder: {project_path}")
        
        # Prepare file metadata
        file_metadata = []
        
        # Save each file
        for file_info in files_data:
            file_path = os.path.join(project_path, file_info['name'])
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(file_info['content'])
            print(f"DEBUG: Saved file: {file_path}")
            
            # Add to metadata
            file_metadata.append({
                "name": file_info['name'],
                "type": file_info.get('type', 'unknown'),
                "size": len(file_info['content'])
            })
        
        # Create metadata.json
        metadata = {
            "project_id": project_id,
            "project_name": project_name,
            "project_path": project_path,
            "created_at": datetime.now().isoformat(),
            "original_prompt": original_prompt,
            "files": file_metadata,
            "change_history": []
        }
        
        metadata_path = os.path.join(project_path, "metadata.json")
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        print(f"DEBUG: Created metadata file: {metadata_path}")
        
        print(f"DEBUG: Successfully saved all files to {project_path}")
        return {
            "status": True, 
            "project_path": project_path, 
            "project_name": project_name,
            "metadata": metadata
        }
    except Exception as e:
        print(f"DEBUG: Save error: {e}")
        return {"status": False, "error": str(e)}

# Data directory
DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "data"))
os.makedirs(DATA_DIR, exist_ok=True)


@router.get("/")
async def ai_root():
    """AI router root endpoint"""
    return {"message": "AI Router is working", "endpoints": ["/assistant/test", "/assistant/chat"]}


@router.post("/generate-questions", response_model=QuestionResponse)
async def generate_questions(request: QuestionRequest):
    """Generate dynamic questions based on the user's prompt using Groq AI."""
    try:
        response = await groq_service.generate_questions(request.prompt)
        
        questions = []
        keyword = None
        category = None
        
        if isinstance(response, dict):
            questions = response.get("questions", [])
            for question in questions:
                if "answer" not in question:
                    question["answer"] = None
            keyword = response.get("keyword")
            category = response.get("category")
        
        return {
            "questions": questions,
            "keyword": keyword,
            "category": category
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/api/save-metadata")
async def save_metadata(payload: SaveMetadataRequest) -> Dict[str, Any]:
    """Save website metadata to file system."""
    if not payload.features:
        raise HTTPException(status_code=400, detail="At least one feature must be provided")

    metadata_id = f"metadata-{datetime.utcnow().strftime('%Y%m%d%H%M%S%f')}"
    file_path = os.path.join(DATA_DIR, f"{metadata_id}.json")

    feature_records = build_feature_payload(payload.features)
    
    website_info_dict = payload.website_info.dict()
    if not isinstance(website_info_dict.get('questions_answers'), dict):
        website_info_dict['questions_answers'] = {}

    record = {
        "metadata_id": metadata_id,
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "prompt": payload.prompt,
        "analysis": payload.analysis,
        "website_info": website_info_dict,
        "theme": payload.theme or {},
        "features": feature_records,
        "user_inputs": payload.user_inputs,
        "interactions": payload.interactions or []
    }

    with open(file_path, "w", encoding="utf-8") as fp:
        json.dump(record, fp, indent=2, ensure_ascii=False)

    return {
        "message": "Metadata saved successfully",
        "metadata_id": metadata_id,
        "file_path": file_path
    }


@router.post("/chat")
async def chat(payload: ChatRequest, http_request: Request):
    """Generate website code using Gemini AI with streaming response."""
    prompt = payload.prompt
    
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 🔥 METADATA INTEGRATION: Load Q&A data to personalize website generation
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    enhanced_prompt = prompt
    metadata_loaded = False
    
    if payload.metadata_id:
        try:
            metadata_path = os.path.join(DATA_DIR, f"{payload.metadata_id}.json")
            if os.path.exists(metadata_path):
                print(f"📂 Loading metadata from: {metadata_path}")
                with open(metadata_path, 'r', encoding='utf-8') as f:
                    metadata = json.load(f)
                
                # Build enhanced prompt with Q&A data
                from AI.services.helpers import build_enhanced_prompt
                enhanced_prompt = build_enhanced_prompt(prompt, metadata)
                metadata_loaded = True
                
                print(f"✅ Enhanced prompt created!")
                print(f"📊 Prompt length: {len(enhanced_prompt)} chars")
                print(f"📝 Preview:\n{enhanced_prompt[:600]}...")
            else:
                print(f"⚠️ Metadata file not found: {metadata_path}")
        except Exception as e:
            print(f"⚠️ Error loading metadata: {e}")
            import traceback
            traceback.print_exc()
    
    # Detect multi-file request
    lowered_prompt = enhanced_prompt.lower()
    is_multi_file_request = any(trigger in lowered_prompt for trigger in [
        'multi-file', 'multi file', 'multiple files', 'folder structure'
    ])
    
    # Collect generated files for saving
    generated_files = []
    
    async def event_generator():
        if not groq_service.enabled:
            error_msg = "Groq API key not configured. Set GROQ_API_KEY in your environment."
            yield f"data: {json.dumps({'type': 'error', 'error': error_msg, 'success': False})}\n\n"
            return
        
        try:
            # Show appropriate status message
            if metadata_loaded:
                yield f"data: {json.dumps({'type': 'status', 'message': '🎨 Generating personalized website with your preferences...', 'stage': 'init'})}\n\n"
            else:
                yield f"data: {json.dumps({'type': 'status', 'message': 'Thinking...', 'stage': 'init'})}\n\n"
            
            # Generate website code with enhanced prompt
            if is_multi_file_request:
                yield f"data: {json.dumps({'type': 'status', 'message': 'Generating multi-file project...', 'stage': 'generating'})}\n\n"
                response_data = await groq_service.generate_website(enhanced_prompt, True, PROJECT_STRUCTURE_SCHEMA)
                
                # Ensure response_data is a dict
                if isinstance(response_data, dict) and "files" in response_data:
                    for file in response_data["files"]:
                        file_info = {'name': file['path'], 'content': file['content'], 'type': file['type']}
                        generated_files.append(file_info)
                        yield f"data: {json.dumps({'type': 'file', 'file': {'name': file['path'], 'content': file['content'], 'type': file['type']}})}\n\n"
            
            else:
                yield f"data: {json.dumps({'type': 'status', 'message': 'Generating HTML, CSS, and JavaScript...', 'stage': 'generating'})}\n\n"
                response_data = await groq_service.generate_website(enhanced_prompt, False, GENERATE_HTML_SCHEMA)
                
                # Ensure response_data is a dict
                if not isinstance(response_data, dict):
                    raise Exception(f"Invalid response format from Gemini. Expected dict, got {type(response_data)}")
                
                if "pages" in response_data:
                    for page in response_data["pages"]:
                        filename = page.get("filename", "index.html")
                        content = page.get("body", "")
                        file_info = {'name': filename, 'content': content, 'type': 'html'}
                        generated_files.append(file_info)
                        yield f"data: {json.dumps({'type': 'file', 'file': {'name': filename, 'content': content, 'type': 'html'}})}\n\n"
                
                if "css" in response_data and response_data["css"]:
                    file_info = {'name': 'styles.css', 'content': response_data['css'], 'type': 'css'}
                    generated_files.append(file_info)
                    yield f"data: {json.dumps({'type': 'file', 'file': {'name': 'styles.css', 'content': response_data['css'], 'type': 'css'}})}\n\n"
                    
                if "js" in response_data and response_data["js"]:
                    file_info = {'name': 'script.js', 'content': response_data['js'], 'type': 'javascript'}
                    generated_files.append(file_info)
                    yield f"data: {json.dumps({'type': 'file', 'file': {'name': 'script.js', 'content': response_data['js'], 'type': 'javascript'}})}\n\n"
            
            # Save files to static folder
            if generated_files:
                # Use provided project_id or generate default
                project_id = payload.project_id or f"project_{datetime.now().strftime('%H%M%S')}"
                folder_name = payload.folder_name  # Extract folder_name from payload
                
                # If folder_name not provided, try to get it from database
                if not folder_name and project_id and project_id.isdigit():
                    try:
                        # Import database dependencies
                        import sys
                        sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'web_builder'))
                        from web_builder.app.db.session import SessionLocal
                        from web_builder.app.models.project import Project
                        
                        db = SessionLocal()
                        try:
                            # Query project by ID
                            project = db.query(Project).filter(Project.id == int(project_id)).first()
                            if project and project.folder_path:
                                # Use the full folder path from database
                                folder_name = project.folder_path
                                print(f"DEBUG: Auto-loaded folder_path from database: {folder_name}")
                        finally:
                            db.close()
                    except Exception as e:
                        print(f"DEBUG: Could not load folder_path from database: {e}")
                
                print(f"DEBUG: About to save {len(generated_files)} files for project {project_id}")
                print(f"DEBUG: Folder name: {folder_name}")
                yield f"data: {json.dumps({'type': 'status', 'message': 'Saving files to project folder...', 'stage': 'saving'})}\n\n"
                save_result = save_files_to_project(project_id, generated_files, prompt, folder_name)
                print(f"DEBUG: Save result: {save_result}")
                if save_result.get('status'):
                    yield f"data: {json.dumps({'type': 'save_success', 'message': 'Files saved successfully!', 'project_info': save_result})}\n\n"
            else:
                print(f"DEBUG: No files to save. generated_files: {len(generated_files)}")
            
            yield f"data: {json.dumps({'type': 'complete', 'response': response_data, 'isMultiFile': is_multi_file_request, 'success': True})}\n\n"
            
        except Exception as e:
            print(f"Error: {e}")
            yield f"data: {json.dumps({'type': 'error', 'error': str(e), 'success': False})}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.post("/edit-code")
async def edit_code(request: dict):
    """
    Make targeted edits to existing code based on user instruction.
    
    Example request:
    {
        "instruction": "change the submit button background color to red",
        "current_code": "<button class='submit-btn'>Submit</button>",
        "file_type": "html",
        "context": {"selector": ".submit-btn"}
    }
    """
    from AI.services.code_editor_service import code_editor_service
    
    try:
        instruction = request.get("instruction", "")
        current_code = request.get("current_code", "")
        file_type = request.get("file_type", "html")
        context = request.get("context")
        
        if not instruction or not current_code:
            raise HTTPException(
                status_code=400,
                detail="Both 'instruction' and 'current_code' are required"
            )
        
        result = await code_editor_service.edit_code(
            instruction=instruction,
            current_code=current_code,
            file_type=file_type,
            context=context
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/assistant/test")
async def test_assistant():
    """Test endpoint to verify assistant router is working"""
    return {"message": "Assistant router is working", "status": "ok"}


@router.post("/assistant/chat", response_model=AssistantChatResponse)
async def assistant_chat(request: AssistantChatRequest):
    """
    WebDev Guide Assistant - Two-phase AI consultant for web development.
    
    **Advisory Mode (Default):**
    - Provides conversational advice and suggestions
    - No code output, just guidance
    
    **Implementation Mode:**
    - Activated by trigger phrases: "apply it", "implement this", "change it", etc.
    - Returns structured JSON with code changes
    
    **Interaction Types:**
    - text_to_text: Text input, text output (default)
    - voice_to_text: Voice input, text output
    - text_to_voice: Text input, voice output (with TTS)
    - voice_to_voice: Voice input, voice output (with TTS)
    
    Example Advisory Request:
    {
        "message": "What color should I use for my CTA button?",
        "conversation_history": [],
        "interaction_type": "text_to_text"
    }
    
    Example Implementation Request with Voice:
    {
        "message": "Apply the red color you suggested",
        "conversation_history": [...],
        "current_code": "<button class='cta'>Click</button>",
        "interaction_type": "text_to_voice"
    }
    """
    print(f"DEBUG: === Assistant Chat Endpoint Called ===")
    print(f"DEBUG: Received assistant chat request: {request}")
    print(f"DEBUG: Request type: {type(request)}")
    print(f"DEBUG: Request message: {request.get_message()}")
    print(f"DEBUG: *** INTERACTION TYPE: '{request.interaction_type}' ***")
    print(f"DEBUG: Conversation history: {request.conversation_history}")
    print(f"DEBUG: Raw request dict: {request.model_dump()}")
    
    try:
        print(f"DEBUG: Calling assistant_service.chat...")
        response = await assistant_service.chat(request)
        print(f"DEBUG: Service returned response: {response}")
        print(f"DEBUG: Response type: {type(response)}")
        print(f"DEBUG: Response dict: {response.model_dump()}")
        
        # Check if we need to generate audio (text_to_voice or voice_to_voice)
        needs_audio = request.interaction_type in ["text_to_voice", "voice_to_voice"]
        print(f"DEBUG: *** NEEDS AUDIO: {needs_audio} (interaction_type='{request.interaction_type}') ***")
        
        if needs_audio:
            print(f"DEBUG: Generating audio for interaction type: {request.interaction_type}")
            try:
                # Generate speech from the response text
                audio_data, audio_format = await tts_service.generate_speech(response.response)
                
                print(f"DEBUG: Audio generated successfully. Format: {audio_format}, Size: {len(audio_data)} bytes")
                
                # Create a new response object with audio data (Pydantic models are immutable)
                response = AssistantChatResponse(
                    mode=response.mode,
                    response=response.response,
                    code_change=response.code_change,
                    audio_data=audio_data,
                    audio_format=audio_format,
                    success=response.success,
                    error=response.error
                )
                
            except Exception as audio_error:
                print(f"DEBUG: Audio generation failed: {audio_error}")
                import traceback
                print(f"DEBUG: Audio error traceback: {traceback.format_exc()}")
                # Don't fail the entire request if audio generation fails
                # Create new response with error message
                response = AssistantChatResponse(
                    mode=response.mode,
                    response=response.response,
                    code_change=response.code_change,
                    audio_data=None,
                    audio_format=None,
                    success=response.success,
                    error=f"Audio generation failed: {str(audio_error)}"
                )
        
        return response
        
    except Exception as e:
        print(f"DEBUG: Exception in assistant_chat: {e}")
        import traceback
        print(f"DEBUG: Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=str(e))


