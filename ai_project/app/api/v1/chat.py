"""
Chat/Project Builder API Routes
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict
from ai_project.app.services.llm_service import generate_project_structure, parse_llm_response
from ai_project.app.utils.file_ops import save_project_to_disk, read_project_from_disk
from ai_project.app.core.config import settings
import uuid
import json


router = APIRouter(prefix="/api/chat", tags=["chat"])


class FileAttachment(BaseModel):
    name: str
    content: str


class ChatRequest(BaseModel):
    message: str
    files: Optional[List[FileAttachment]] = None
    session_id: Optional[str] = None


@router.post("/generate-project")
async def generate_project(request: ChatRequest):
    """
    Generate project structure from blueprint or user message
    This endpoint accepts a blueprint (or any message) and generates a complete project structure
    """
    # Generate or use existing session_id
    session_id = request.session_id or str(uuid.uuid4())
    session_dir = settings.projects_dir / session_id
    session_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"Session: {session_id}, Files: {len(request.files) if request.files else 0}")
    
    # Construct the user message with file contents
    user_content = request.message
    if request.files:
        user_content += "\n\nAttached Files:\n"
        for file in request.files:
            user_content += f"\n--- {file.name} ---\n{file.content}\n"
            
    # Add current project state to context if it exists
    current_project = read_project_from_disk(session_dir)
    if current_project and current_project.get("children"):
        # Convert to JSON string for LLM context
        # We limit the size to avoid token overflow if project is huge, 
        # but for now we assume it fits in context
        project_json = json.dumps(current_project, indent=2)
        user_content += f"\n\nCURRENT PROJECT STATE (JSON):\n{project_json}\n\nINSTRUCTION: Based on the current state above, apply the requested changes. You may return a partial JSON structure containing ONLY the files that need to be created or updated. Unchanged files can be omitted."
        
        # Find existing project root name to enforce consistency
        existing_root_name = None
        for child in current_project.get("children", []):
            if child.get("type") == "directory":
                existing_root_name = child.get("name")
                break
        
        if existing_root_name:
            user_content += f"\n\nCRITICAL: The project root directory is named '{existing_root_name}'. You MUST use this exact name for the root directory in your JSON response. Do NOT create a new project folder with a different name."
    
    try:
        content = generate_project_structure(user_content)
        
        print(f"Raw LLM Output length: {len(content)}")
        
        try:
            llm_result = parse_llm_response(content)
            
            response_text = llm_result.get("message", "Project updated successfully.")
            project_structure = llm_result.get("project_structure")
            
            full_project_structure = None
            
            if project_structure:
                # Save project to disk (merges/overwrites existing files)
                save_project_to_disk(project_structure, session_dir)
                
                # Read full updated project from disk to return to frontend
                # This ensures the frontend gets the complete merged state
                full_project_structure = read_project_from_disk(session_dir)
            else:
                # If no structure returned (e.g. refusal), return current state
                full_project_structure = read_project_from_disk(session_dir)
            
            return {
                "response": response_text,
                "project_structure": full_project_structure,
                "session_id": session_id
            }
            
        except Exception as e:
            print(f"Failed to parse JSON: {e}")
            print(f"Attempted to parse: {content[:500]}...")
            
            # Save raw output for debugging
            debug_file = session_dir / "debug_raw_output.txt"
            debug_file.write_text(content, encoding="utf-8")
            
            project_structure = {
                "name": "error",
                "type": "file",
                "content": f"Failed to generate valid JSON.\n\nError: {e}\n\nThe raw LLM output has been saved to debug_raw_output.txt in your session folder.\n\nPlease try:\n1. Simplifying your request\n2. Being more specific about what you want\n3. Reducing the size of attached files"
            }
            response_text = "Failed to generate valid project structure."

            return {
                "response": response_text,
                "project_structure": project_structure,
                "session_id": session_id
            }
        
    except Exception as e:
        print(f"Error calling LLM: {e}")
        raise HTTPException(status_code=500, detail=str(e))
