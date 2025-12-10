from pydantic import BaseModel
from typing import Optional, Dict, Any


class CodeEditRequest(BaseModel):
    """Request to edit specific parts of existing code."""
    instruction: str  # e.g., "change the submit button background color to red"
    current_code: str  # The current HTML/CSS/JS code
    file_type: str  # "html", "css", "javascript"
    context: Optional[Dict[str, Any]] = None  # Additional context like selector, element ID, etc.


class CodeEditResponse(BaseModel):
    """Response with the edited code."""
    success: bool
    modified_code: str
    changes_made: str  # Description of what was changed
    error: Optional[str] = None
