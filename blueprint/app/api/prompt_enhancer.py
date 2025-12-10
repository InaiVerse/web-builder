from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ..services.llm_service import LLMService
router = APIRouter()
class PromptRequest(BaseModel):
    prompt: str
@router.post("/enhance-prompt")
async def enhance_prompt(request: PromptRequest):
    """
    Enhance user's prompt with better structure and detail
    """
    try:
        # Validate input
        if not request.prompt or len(request.prompt.strip()) < 5:
            raise HTTPException(
                status_code=400,
                detail="Prompt must be at least 5 characters long"
            )
        # Create prompt enhancement system prompt
        system_prompt = """
        You are an expert prompt engineer. Your task is to take a basic user prompt and improve it with better structure and detail.
        CRITICAL INSTRUCTIONS:
        - NEVER include any introductory phrases like "Here's an improved version of the prompt:", "Improved prompt:", or similar
        - NEVER add any explanations, greetings, or additional text
        - ONLY return the improved prompt text itself - nothing else
        - Do NOT use quotes around the improved prompt
        - Do NOT generate the full blueprint. Only improve the prompt itself.
        Focus on:
        1. Better structure and clarity
        2. More specific details and requirements
        3. Professional tone and comprehensive scope
        4. Technical considerations and features
        5. Design and user experience elements
        IMPORTANT: You MUST transform the basic prompt into a detailed, professional description. Do NOT simply repeat the original prompt.
        Examples:
        Input: "cafe website"
        Output: A warm and inviting website for Sneh Cafe, featuring a detailed menu with prices and descriptions, a contact page displaying location and opening hours, and an appealing photo gallery. Use a color scheme of coffee brown, cream, and soft green.
        Input: "task management app"
        Output: A comprehensive task management application with intuitive user interface, featuring task creation and organization, priority settings, due date tracking, team collaboration tools, and progress analytics. Implement with modern design patterns and responsive layout for seamless cross-device experience.
        Input: "blog platform"
        Output: A modern blog platform with clean, minimalist design featuring article creation and editing, user authentication, comment system, category organization, search functionality, and social media integration. Use a professional color palette with excellent typography and responsive design.
        Keep the improved prompt concise but comprehensive (2-4 sentences max). Always add specific features, design elements, and technical details.
        """
        # Generate improved prompt
        llm_service = LLMService()
        improved_prompt = await llm_service.generate_improved_prompt(request.prompt, system_prompt)
        return {
            "success": True,
            "original_prompt": request.prompt,
            "improved_prompt": improved_prompt
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Prompt enhancement failed: {str(e)}"
        )