from pydantic import BaseModel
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
    
    def add_question_answer(self, question_id: str, question: str, answer: Any, question_type: Optional[str] = None, options: Optional[List[Any]] = None):
        self.questions_answers[question_id] = {
            "question": question,
            "answer": answer,
            "type": question_type,
            "options": options
        }
    
    def get_missing_fields(self) -> List[str]:
        """Get list of required fields that are missing or empty"""
        missing = []
        required_fields = ['business_type', 'goal']
        
        for field in required_fields:
            if not getattr(self, field, None):
                missing.append(field)
        
        return missing
