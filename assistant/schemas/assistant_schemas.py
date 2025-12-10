"""
Assistant Schemas - Request/Response models for the WebDev Guide assistant
"""
from typing import List, Optional, Dict, Any, Literal
from pydantic import BaseModel, Field, model_validator


class SelectedElementInfo(BaseModel):
    """Information about the currently selected element in the preview"""
    selector: str = Field(..., description="CSS selector for the selected element (e.g., 'header > nav > button.cta')")
    tag_name: str = Field(..., description="HTML tag name (e.g., 'button', 'div', 'h1')")
    html_snippet: Optional[str] = Field(None, description="Outer HTML snippet of the element (truncated if too long)")
    inner_text: Optional[str] = Field(None, description="Text content of the element")
    current_styles: Optional[Dict[str, str]] = Field(None, description="Current computed/inline styles (e.g., {'background-color': 'red', 'color': 'white'})")
    attributes: Optional[Dict[str, str]] = Field(None, description="Element attributes (class, id, etc.)")
    parent_selector: Optional[str] = Field(None, description="CSS selector for parent element")
    position_in_file: Optional[Dict[str, int]] = Field(None, description="Line number range in the file {'start': 10, 'end': 15}")
    file_name: Optional[str] = Field(None, description="File where this element is located (e.g., 'index.html')")


class ConversationMessage(BaseModel):
    """Single message in conversation history"""
    role: str = Field(..., description="Role: 'user' or 'assistant'")
    content: str = Field(..., description="Message content")


class AssistantChatRequest(BaseModel):
    """Request model for assistant chat endpoint"""
    message: Optional[str] = Field(
        None,
        description="User's message to the assistant"
    )
    prompt: Optional[str] = Field(
        None,
        description="Alternative field for user's message (for backward compatibility)"
    )
    conversation_history: List[ConversationMessage] = Field(
        default=[],
        description="Previous conversation messages for context"
    )
    current_code: Optional[str] = Field(
        None,
        description="Current code context (HTML/CSS/JS) if applicable"
    )
    project_id: Optional[str] = Field(
        None,
        description="Project ID to load saved code context (auto-loads latest if None)"
    )
    folder_name: Optional[str] = Field(
        None,
        description="Exact folder name to use for saving/loading project files"
    )
    auto_load_context: bool = Field(
        default=True,
        description="Whether to automatically load the latest project context if project_id is not provided"
    )
    file_type: Optional[str] = Field(
        None,
        description="Type of code file: 'html', 'css', or 'js'"
    )
    interaction_type: Literal["text_to_text", "voice_to_text", "text_to_voice", "voice_to_voice"] = Field(
        default="text_to_text",
        description="Type of interaction: text_to_text, voice_to_text, text_to_voice, or voice_to_voice"
    )
    current_file: Optional[str] = Field(
        None,
        description="Currently open file in preview (e.g., 'about.html', 'index.html')"
    )
    selected_element: Optional[SelectedElementInfo] = Field(
        None,
        description="Currently selected element in the preview (for targeted changes)"
    )
    
    @model_validator(mode='before')
    @classmethod
    def validate_message_or_prompt(cls, data):
        """Ensure at least one of message or prompt is provided"""
        if isinstance(data, dict):
            if not data.get('message') and not data.get('prompt'):
                raise ValueError('Either message or prompt must be provided')
        return data
    
    def get_message(self) -> str:
        """Get the message from either 'message' or 'prompt' field"""
        return self.message or self.prompt or ""


class AffectedElement(BaseModel):
    """Information about an element that will be affected by a change"""
    selector: str = Field(..., description="CSS selector for the element")
    location: str = Field(..., description="Human-readable location (e.g., 'Header - Order Now button')")
    file: str = Field(..., description="Filename where element is located")
    current_value: Optional[str] = Field(None, description="Current value before change")


class ChangePreview(BaseModel):
    """Preview of what will change before applying"""
    what_will_change: str = Field(..., description="Description of what will change")
    current_value: Optional[str] = Field(None, description="Current value (color, text, size, etc.)")
    new_value: str = Field(..., description="New value that will be applied")
    affected_elements: List[AffectedElement] = Field(default=[], description="List of elements that will be affected")
    visual_impact: str = Field(..., description="Description of visual impact")
    accessibility_note: Optional[str] = Field(None, description="Accessibility considerations (WCAG compliance, contrast ratio, etc.)")
    warnings: List[str] = Field(default=[], description="Any warnings about the change")


class CodeChangeDetails(BaseModel):
    """Details of a code change in Implementation Mode"""
    css_property: Optional[str] = Field(None, description="CSS property to change")
    html_attribute: Optional[str] = Field(None, description="HTML attribute to change")
    old_text: Optional[str] = Field(None, description="Old text to replace (for text content changes)")
    new_text: Optional[str] = Field(None, description="New text to replace with (for text content changes)")
    new_value: Optional[str] = Field(None, description="New value to apply (for CSS/HTML changes)")
    justification: str = Field(..., description="Reason for the change")
    
    # HTML element addition/removal
    html_to_add: Optional[str] = Field(None, description="HTML code to add")
    insert_position: Optional[str] = Field(None, description="Where to insert: 'inside_end', 'inside_start', 'before', 'after'")
    parent_selector: Optional[str] = Field(None, description="Parent element selector")
    element_to_remove: Optional[str] = Field(None, description="Element selector to remove")


class CodeChangeAction(BaseModel):
    """Structured code change action (Implementation Mode output)"""
    action: str = Field(default="apply_change", description="Action type")
    target_element: str = Field(..., description="Target element/selector")
    scope: Optional[str] = Field(default="single", description="Scope: 'single' for one element, 'all' for all matching elements")
    change_details: CodeChangeDetails = Field(..., description="Change details")


class ExecutionStep(BaseModel):
    """A single step in the execution process for UI display"""
    step_number: int = Field(..., description="Step number (1, 2, 3...)")
    step_type: str = Field(..., description="Type: 'thinking', 'read_file', 'analyze', 'modify', 'write_file', 'complete'")
    title: str = Field(..., description="Short title for the step (e.g., 'Read index.html')")
    description: Optional[str] = Field(None, description="Detailed description of what's happening")
    status: str = Field(default="pending", description="Status: 'pending', 'in_progress', 'completed', 'error'")
    file_name: Optional[str] = Field(None, description="File being operated on (if applicable)")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional step-specific details")

# Enhanced Suggestion Mode Schemas

class ProjectAnalysis(BaseModel):
    """Complete project analysis report"""
    design_system: Dict[str, Any] = Field(..., description="Design framework, colors, fonts, consistency")
    accessibility: Dict[str, Any] = Field(..., description="WCAG compliance, issues, score")
    performance: Dict[str, Any] = Field(..., description="File sizes, load time, optimization opportunities")
    seo: Dict[str, Any] = Field(..., description="Meta tags, headings, SEO score")
    code_quality: Dict[str, Any] = Field(..., description="Best practices, code issues")
    overall_score: int = Field(default=0, description="Overall project health score (0-100)")


class SuggestionOption(BaseModel):
    """Single suggestion option with detailed analysis"""
    option_number: int = Field(..., description="Option number (1, 2, 3, etc.)")
    title: str = Field(..., description="Short title for this option")
    value: str = Field(..., description="The actual value/code for this option")
    pros: List[str] = Field(..., description="List of advantages")
    cons: List[str] = Field(..., description="List of disadvantages")
    effort: str = Field(..., description="Implementation effort: Low/Medium/High")
    effort_score: int = Field(..., description="Effort score 1-10 (1=easiest)")
    impact: str = Field(..., description="Expected impact: Low/Medium/High")
    impact_score: int = Field(..., description="Impact score 1-10 (10=highest impact)")
    best_for: str = Field(..., description="Best use cases for this option")
    implementation: Optional[str] = Field(None, description="How to implement this option")
    additional_info: Optional[Dict[str, Any]] = Field(None, description="Extra context (contrast ratios, performance metrics, etc.)")
    quick_action: Optional[Dict[str, Any]] = Field(
        None,
        description="One-click action data for frontend to trigger implementation mode"
    )


class MultiOptionResponse(BaseModel):
    """Multiple suggestion options for user to choose from"""
    question: str = Field(..., description="The user's original question")
    options: List[SuggestionOption] = Field(..., description="List of suggestion options")
    recommended_option: int = Field(..., description="Recommended option number")
    recommendation_reason: str = Field(..., description="Why this option is recommended")


class ProactiveSuggestion(BaseModel):
    """Auto-generated suggestion without user asking"""
    category: str = Field(..., description="Category: Performance/Accessibility/SEO/Design/Security")
    priority: str = Field(..., description="Priority: Critical/High/Medium/Low")
    title: str = Field(..., description="Short title")
    description: str = Field(..., description="Detailed description")
    impact: str = Field(..., description="Expected impact")
    effort: str = Field(..., description="Implementation effort")
    auto_fixable: bool = Field(default=False, description="Can be auto-fixed by implementation mode")


class IndustryRecommendation(BaseModel):
    """Industry-specific best practice recommendation"""
    industry: str = Field(..., description="Industry name (Music, E-commerce, SaaS, etc.)")
    essential_features: List[Dict[str, Any]] = Field(..., description="Must-have features for this industry")
    missing_features: List[Dict[str, Any]] = Field(default=[], description="Features missing from current project")
    design_recommendations: List[str] = Field(..., description="Design best practices")
    performance_tips: List[str] = Field(..., description="Performance optimization tips")
    priority_actions: List[Dict[str, Any]] = Field(default=[], description="Top priority action items")


class AssistantChatResponse(BaseModel):
    """Response model for assistant chat endpoint"""
    mode: str = Field(..., description="Current mode: 'advisory' or 'implementation'")
    response: str = Field(..., description="Assistant's text response")
    code_change: Optional[CodeChangeAction] = Field(
        None,
        description="Structured code change (only in Implementation Mode)"
    )
    change_preview: Optional[ChangePreview] = Field(
        None,
        description="Preview of what will change (shown before applying in Implementation Mode)"
    )
    project_id: Optional[str] = Field(
        None,
        description="ID of the project that was modified (only in Implementation Mode)"
    )
    updated_files: Optional[List[str]] = Field(
        None,
        description="List of files that were updated (only in Implementation Mode)"
    )
    updated_file_contents: Optional[Dict[str, str]] = Field(
        None,
        description="Map of filename to full file content for files that were modified (for real-time code panel updates)"
    )
    ui_navigation: Optional[Dict[str, Any]] = Field(
        None,
        description="UI navigation instructions after applying changes (e.g., switch to code panel, then preview panel)"
    )
    audio_data: Optional[str] = Field(
        None,
        description="Base64-encoded audio data (only for text_to_voice and voice_to_voice interactions)"
    )
    audio_format: Optional[str] = Field(
        None,
        description="Audio format (e.g., 'mp3')"
    )
    # Selected element context (for targeted edits)
    selected_element_context: Optional[Dict[str, Any]] = Field(
        None,
        description="Context about the selected element that was modified (selector, tag, etc.)"
    )
    code_highlight: Optional[Dict[str, Any]] = Field(
        None,
        description="Code highlight info for code editor (file, start_line, end_line, selector)"
    )
    # Enhanced Suggestion Mode Fields
    project_analysis: Optional[ProjectAnalysis] = Field(
        None,
        description="Complete project analysis (Advisory Mode)"
    )
    multi_options: Optional[MultiOptionResponse] = Field(
        None,
        description="Multiple suggestion options (Advisory Mode)"
    )
    proactive_suggestions: Optional[List[ProactiveSuggestion]] = Field(
        None,
        description="Auto-generated recommendations (Advisory Mode)"
    )
    industry_recommendations: Optional[IndustryRecommendation] = Field(
        None,
        description="Industry-specific best practices (Advisory Mode)"
    )
    # Execution progress for step-by-step UI display
    execution_steps: Optional[List[Dict[str, Any]]] = Field(
        None,
        description="List of execution steps for showing progress in UI (Implementation Mode)"
    )
    # Preview refresh control
    should_refresh_preview: bool = Field(
        default=False,
        description="Whether the frontend should refresh the preview iframe (True after successful implementation mode changes)"
    )
    refresh_timestamp: Optional[int] = Field(
        None,
        description="Unix timestamp of last file update (use as cache buster query param)"
    )
    success: bool = Field(default=True, description="Whether the request succeeded")
    error: Optional[str] = Field(None, description="Error message if any")
