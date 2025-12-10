"""
Assistant Service - Service layer for assistant operations
"""
from typing import Dict, Any
from assistant.assistant_manager import assistant_manager
from assistant.schemas.assistant_schemas import (
    AssistantChatRequest,
    AssistantChatResponse,
    ConversationMessage
)


class AssistantService:
    """Service layer for WebDev Guide assistant"""
    
    def __init__(self):
        """Initialize the assistant service"""
        self.manager = assistant_manager
    
    async def chat(self, request: AssistantChatRequest) -> AssistantChatResponse:
        """
        Process a chat message from the user
        
        Args:
            request: Chat request with message and context
            
        Returns:
            AssistantChatResponse with mode, response, and optional enhanced data
        """
        print(f"DEBUG: AssistantService.chat called with message: {request.get_message()}")
        
        # Log selected element info if present
        if hasattr(request, 'selected_element') and request.selected_element:
            print(f"DEBUG: 🎯 SELECTED ELEMENT: {request.selected_element.selector} ({request.selected_element.tag_name})")
        else:
            print("DEBUG: No element selected")
        
        try:
            # Process the message with enhanced features
            (mode, response_text, code_change, project_id, updated_files, file_contents,
             project_analysis, multi_options, proactive_suggestions, industry_recommendations,
             selected_element_context, code_highlight, execution_steps) = await self.manager.process_message(
                message=request.get_message(),
                conversation_history=request.conversation_history,
                current_code=request.current_code,
                project_id=request.project_id,
                folder_name=getattr(request, 'folder_name', None),
                auto_load_context=getattr(request, 'auto_load_context', True),
                current_file=getattr(request, 'current_file', None),
                selected_element=getattr(request, 'selected_element', None)  # Pass selected element
            )
            
            print(f"DEBUG: Manager returned mode: {mode}, response: {response_text[:100]}...")
            
            # Build response
            ui_nav = None
            if mode == "implementation" and updated_files:
                # Add UI navigation instructions for successful code changes
                ui_nav = {
                    "sequence": ["code_panel", "preview_panel"],
                    "message": "Changes applied! Switching to code view, then preview.",
                    "highlight_files": updated_files
                }
            
            # Determine if preview should refresh (only when files were actually updated)
            should_refresh = bool(mode == "implementation" and updated_files and len(updated_files) > 0)
            refresh_ts = None
            if should_refresh:
                import time
                refresh_ts = int(time.time() * 1000)  # Milliseconds for cache busting
                print(f"DEBUG: 🔄 PREVIEW REFRESH TRIGGERED! timestamp={refresh_ts}, files={updated_files}")
            
            return AssistantChatResponse(
                mode=mode,
                response=response_text,
                code_change=code_change,
                project_id=project_id,
                updated_files=updated_files,
                updated_file_contents=file_contents,
                ui_navigation=ui_nav,
                # Enhanced suggestion mode fields
                project_analysis=project_analysis,
                multi_options=multi_options,
                proactive_suggestions=proactive_suggestions,
                industry_recommendations=industry_recommendations,
                # Selected element context for frontend
                selected_element_context=selected_element_context,
                code_highlight=code_highlight,
                # Execution steps for step-by-step progress UI
                execution_steps=execution_steps,
                # Preview refresh control
                should_refresh_preview=should_refresh,
                refresh_timestamp=refresh_ts,
                success=True
            )
            
        except Exception as e:
            print(f"DEBUG: Exception in AssistantService.chat: {e}")
            import traceback
            traceback.print_exc()
            # Return error response
            return AssistantChatResponse(
                mode="advisory",
                response="I apologize, but I encountered an error processing your request. Please try again.",
                ui_navigation=None,
                success=False,
                error=str(e)
            )


# Create singleton instance
assistant_service = AssistantService()
