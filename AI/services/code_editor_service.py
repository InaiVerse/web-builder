import json
from typing import Optional
import groq
from AI.config import settings


class CodeEditorService:
    """Service for making targeted edits to existing code."""
    
    def __init__(self):
        self.client = groq.Client(api_key=settings.GROQ_API_KEY)
        self.model = settings.MODEL_NAME
        self.enabled = True
    
    async def edit_code(
        self,
        instruction: str,
        current_code: str,
        file_type: str,
        context: Optional[dict] = None
    ) -> dict:
        """
        Make targeted edits to code based on user instruction.
        
        Args:
            instruction: What to change (e.g., "change button color to red")
            current_code: The current code to modify
            file_type: Type of code (html, css, javascript)
            context: Additional context like element selectors
            
        Returns:
            Dict with modified_code and changes_made
        """
        if not self.enabled:
            raise Exception("Groq API is not enabled. Please configure GROQ_API_KEY.")
        
        try:
            # Create a focused prompt for code editing
            edit_prompt = f"""You are a precise code editor. Make ONLY the specific change requested by the user.

CURRENT CODE ({file_type}):
```{file_type}
{current_code}
```

USER INSTRUCTION: {instruction}

RULES:
1. Make ONLY the specific change requested
2. Do NOT rewrite or restructure the entire code
3. Preserve all existing functionality
4. Keep the same code style and formatting
5. Return the COMPLETE modified code (not just the changed part)
6. Explain exactly what you changed

Return a JSON object with:
- "modified_code": The complete code with the change applied
- "changes_made": A brief description of what was changed
"""

            # Use Groq for intelligent code editing
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert code editor who makes precise, targeted changes to code. Always respond with valid JSON only."
                    },
                    {
                        "role": "user",
                        "content": edit_prompt
                    }
                ],
                model=self.model,
                temperature=0.3,  # Lower temperature for more precise edits
                max_tokens=8000,
                response_format={"type": "json_object"}
            )
            
            response_data = json.loads(chat_completion.choices[0].message.content)
            return {
                "success": True,
                "modified_code": response_data["modified_code"],
                "changes_made": response_data["changes_made"],
                "error": None
            }
            
        except Exception as e:
            print(f"Error editing code: {e}")
            return {
                "success": False,
                "modified_code": current_code,  # Return original on error
                "changes_made": "",
                "error": str(e)
            }


# Singleton instance
code_editor_service = CodeEditorService()
