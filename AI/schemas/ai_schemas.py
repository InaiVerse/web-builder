from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class QuestionAnswer(BaseModel):
    id: str
    question: str
    answer: Optional[Any] = None
    type: Optional[str] = None
    options: Optional[List[Any]] = None


class WebsiteInfo(BaseModel):
    business_type: str = ""
    style: str = ""
    color_preference: str = ""
    tone: str = ""
    pages_required: List[str] = []
    features_required: List[str] = []
    questions_answers: Dict[str, Dict[str, Any]] = {}
    
    def get_missing_fields(self) -> List[str]:
        """Get list of required fields that are missing or empty"""
        missing = []
        required_fields = ['business_type', 'goal']
        
        for field in required_fields:
            if not getattr(self, field, None):
                missing.append(field)
        
        return missing


class QuestionRequest(BaseModel):
    prompt: str = Field(..., description="The user's input prompt")


class QuestionResponse(BaseModel):
    questions: List[Dict[str, Any]] = Field(..., description="List of generated questions")
    keyword: Optional[str] = Field(None, description="Extracted business keyword")
    category: Optional[str] = Field(None, description="Extracted business category")


class FeatureInput(BaseModel):
    label: str
    description: Optional[str] = None
    selected: bool = True
    category: Optional[str] = None


class SaveMetadataRequest(BaseModel):
    prompt: str
    website_info: WebsiteInfo
    theme: Optional[Dict[str, Any]] = None
    features: List[FeatureInput]
    user_inputs: Dict
    analysis: Optional[str] = None
    interactions: Optional[List[Dict[str, Any]]] = None


class ChatRequest(BaseModel):
    prompt: str
    project_id: Optional[str] = None
    folder_name: Optional[str] = None  # Exact folder name to save files in
    metadata_id: Optional[str] = None  # Metadata ID from /api/save-metadata for enhanced generation



# Gemini schema definitions for structured output
GENERATE_HTML_SCHEMA = {
    "type": "object",
    "properties": {
        "pages": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "filename": {"type": "string"},
                    "label": {"type": "string"},
                    "body": {"type": "string"}
                },
                "required": ["id", "filename", "label", "body"]
            }
        },
        "css": {"type": "string"},
        "js": {"type": "string"}
    },
    "required": ["pages", "css", "js"]
}

PROJECT_STRUCTURE_SCHEMA = {
    "type": "object",
    "properties": {
        "files": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "content": {"type": "string"},
                    "type": {"type": "string"}
                },
                "required": ["path", "content", "type"]
            }
        },
        "mainEntry": {"type": "string"},
        "description": {"type": "string"}
    },
    "required": ["files", "mainEntry", "description"]
}
