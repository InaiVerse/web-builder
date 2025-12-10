"""
Assistant Manager - Core logic for the WebDev Guide assistant

Manages:
- System prompt loading and formatting
- Mode detection (Advisory vs Implementation)
- Groq API interaction
- Response parsing and validation
"""
import os
import json
import re
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from groq import Groq
from dotenv import load_dotenv
import glob

from assistant.schemas.assistant_schemas import (
    ConversationMessage,
    CodeChangeAction,
    CodeChangeDetails,
    ProjectAnalysis,
    SuggestionOption,
    MultiOptionResponse,
    ProactiveSuggestion,
    IndustryRecommendation,
    SelectedElementInfo
)

# Import new services
from assistant.services.project_analyzer import project_analyzer
from assistant.services.suggestion_engine import suggestion_engine
from assistant.services.industry_rules import industry_rules

# Import intelligent services (Phase 5B)
try:
    from assistant.services.element_locator import element_locator
    from assistant.services.context_manager import context_manager
    INTELLIGENT_SERVICES_AVAILABLE = True
    print("✅ Intelligent services (ElementLocator, ContextManager) loaded successfully")
except ImportError as e:
    INTELLIGENT_SERVICES_AVAILABLE = False
    print(f"⚠️ Intelligent services not available: {e}")

# Load environment variables
load_dotenv()


class AssistantManager:
    """Manages the WebDev Guide assistant's two-phase operation"""
    
    # Trigger phrases for Implementation Mode
    IMPLEMENTATION_TRIGGERS = [
        # English
        "apply it",
        "apply this",
        "apply the",
        "implement this",
        "implement it",
        "change it",
        "make the change",
        "do it",
        "make it",
        "update it",
        "set it to",
        "change to",
        # Hinglish/Hindi
        "apply kr",
        "apply kar",
        "badal do",
        "badal de",
        "change kr",
        "change kar",
        "laga do",
        "laga de",
        "set kr",
        "set kar",
        "बदल दो",
        "बदल दें",
        "लगा दो",
        "लगा दें",
        "सेट करो",
        "सेट कर दो",
        # Gujarati
        "બદલો",
        "લગાવો",
        "સેટ કરો",
    ]
    
    
    def __init__(self):
        """Initialize the assistant manager"""
        # Load system prompt - fix path to be relative to this file
        current_dir = Path(__file__).parent
        prompt_path = current_dir / "prompts" / "webdev_guide_prompt.txt"
        
        if not prompt_path.exists():
            raise FileNotFoundError(f"Prompt file not found at: {prompt_path}")
        
        with open(prompt_path, "r", encoding="utf-8") as f:
            self.system_prompt = f.read()
        
        # Configure Groq
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not found in environment")
        
        self.client = Groq(api_key=api_key)
        self.model_name = os.getenv("MODEL_NAME", "llama-3.3-70b-versatile")
        
        # Initialize context manager if available
        if INTELLIGENT_SERVICES_AVAILABLE:
            self.context = context_manager
            self.element_finder = element_locator
            print("✅ Context-aware assistance enabled")
        else:
            self.context = None
            self.element_finder = None
            print("⚠️ Running without context awareness")
    
    def load_project_context(self, project_id: str = None, folder_name: str = None) -> Optional[Dict[str, str]]:
        """Load all files from a project folder"""
        try:
            projects_path = Path("static/projects")
            
            # If folder_name is provided, use it directly
            if folder_name:
                project_folder = projects_path / folder_name
                if not project_folder.exists():
                    print(f"DEBUG: Folder not found: {folder_name}")
                    return None
                print(f"DEBUG: Loading project from folder_name: {project_folder}")
            elif project_id:
                # Find the project folder (might have time prefix or user_id prefix)
                project_folders = [f for f in projects_path.iterdir() if f.is_dir() and project_id in f.name]
                
                if not project_folders:
                    print(f"DEBUG: No project folder found for project_id: {project_id}")
                    return None
                
                # Use the most recent folder
                project_folder = max(project_folders, key=lambda x: x.stat().st_mtime)
                print(f"DEBUG: Loading project from project_id: {project_folder}")
            else:
                print(f"DEBUG: Neither folder_name nor project_id provided")
                return None
            
            # Load all files
            project_files = {}
            for file_path in project_folder.glob("*"):
                if file_path.is_file() and file_path.name != "metadata.json":  # Exclude metadata
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                            project_files[file_path.name] = content
                            print(f"DEBUG: Loaded {file_path.name} ({len(content)} chars)")
                    except Exception as e:
                        print(f"DEBUG: Error loading {file_path.name}: {e}")
            
            return project_files if project_files else None
            
        except Exception as e:
            print(f"DEBUG: Error loading project context: {e}")
            return None
    
    def get_latest_project(self) -> Optional[Dict[str, Any]]:
        """Get the most recently created project with its metadata"""
        try:
            projects_path = Path("static/projects")
            if not projects_path.exists():
                print("DEBUG: Projects directory does not exist")
                return None
            
            # Get all project folders
            project_folders = [f for f in projects_path.iterdir() if f.is_dir()]
            
            if not project_folders:
                print("DEBUG: No projects found")
                return None
            
            # Find projects with metadata and sort by creation time from metadata
            projects_with_metadata = []
            projects_without_metadata = []
            
            for folder in project_folders:
                metadata_path = folder / "metadata.json"
                if metadata_path.exists():
                    try:
                        with open(metadata_path, 'r', encoding='utf-8') as f:
                            metadata = json.load(f)
                            metadata['folder_path'] = str(folder)
                            # Use created_at from metadata for sorting
                            created_at = metadata.get('created_at', '')
                            projects_with_metadata.append((created_at, metadata))
                    except Exception as e:
                        print(f"DEBUG: Error reading metadata from {folder}: {e}")
                        projects_without_metadata.append(folder)
                else:
                    projects_without_metadata.append(folder)
            
            # Prioritize projects with metadata, sorted by creation time (newest first)
            if projects_with_metadata:
                projects_with_metadata.sort(key=lambda x: x[0], reverse=True)
                latest_metadata = projects_with_metadata[0][1]
                print(f"DEBUG: Latest project (with metadata): {latest_metadata.get('project_name')}")
                return latest_metadata
            
            # Fallback to projects without metadata, use file system modification time
            if projects_without_metadata:
                latest_project = max(projects_without_metadata, key=lambda x: x.stat().st_mtime)
                print(f"DEBUG: Latest project (no metadata): {latest_project.name}")
                return {
                    "project_name": latest_project.name,
                    "folder_path": str(latest_project),
                    "created_at": None
                }
            
            return None
                
        except Exception as e:
            print(f"DEBUG: Error getting latest project: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def get_project_metadata(self, project_id: str = None, folder_name: str = None) -> Optional[Dict[str, Any]]:
        """Load metadata.json for a specific project"""
        try:
            projects_path = Path("static/projects")
            
            # If folder_name is provided, use it directly
            if folder_name:
                project_folder = projects_path / folder_name
                if not project_folder.exists():
                    print(f"DEBUG: Folder not found: {folder_name}")
                    return None
            elif project_id:
                project_folders = [f for f in projects_path.iterdir() if f.is_dir() and project_id in f.name]
                
                if not project_folders:
                    print(f"DEBUG: No project folder found for project_id: {project_id}")
                    return None
                
                # Use the most recent folder if multiple matches
                project_folder = max(project_folders, key=lambda x: x.stat().st_mtime)
            else:
                print(f"DEBUG: Neither folder_name nor project_id provided")
                return None
            
            metadata_path = project_folder / "metadata.json"
            
            if not metadata_path.exists():
                print(f"DEBUG: No metadata.json found in {project_folder}")
                return None
            
            with open(metadata_path, 'r', encoding='utf-8') as f:
                metadata = json.load(f)
                metadata['folder_path'] = str(project_folder)
                metadata['folder_name'] = project_folder.name
                return metadata
                
        except Exception as e:
            print(f"DEBUG: Error loading project metadata: {e}")
            return None
    
    def save_code_changes(
        self, 
        project_id: str = None,
        folder_name: str = None,
        file_changes: Dict[str, str] = None,
        change_description: str = ""
    ) -> bool:
        """
        Save updated code back to project folder and update metadata
        
        Args:
            project_id: Project identifier (optional if folder_name provided)
            folder_name: Exact folder name (optional if project_id provided)
            file_changes: Dict of {filename: new_content}
            change_description: Description of what was changed
            
        Returns:
            True if successful, False otherwise
        """
        try:
            projects_path = Path("static/projects")
            
            # If folder_name is provided, use it directly
            if folder_name:
                project_folder = projects_path / folder_name
                if not project_folder.exists():
                    print(f"DEBUG: Folder not found: {folder_name}")
                    return False
            elif project_id:
                # Find project folder
                project_folders = [f for f in projects_path.iterdir() if f.is_dir() and project_id in f.name]
                
                if not project_folders:
                    print(f"DEBUG: No project folder found for project_id: {project_id}")
                    return False
                
                project_folder = max(project_folders, key=lambda x: x.stat().st_mtime)
            else:
                print(f"DEBUG: Neither folder_name nor project_id provided")
                return False
            
            print(f"DEBUG: Saving changes to: {project_folder}")
            
            # Save updated files
            for filename, content in file_changes.items():
                file_path = project_folder / filename
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"DEBUG: Updated {filename}")
            
            # Update metadata with change history
            metadata_path = project_folder / "metadata.json"
            if metadata_path.exists():
                with open(metadata_path, 'r', encoding='utf-8') as f:
                    metadata = json.load(f)
                
                # Add to change history
                change_entry = {
                    "timestamp": datetime.now().isoformat(),
                    "description": change_description,
                    "files_modified": list(file_changes.keys())
                }
                
                if "change_history" not in metadata:
                    metadata["change_history"] = []
                
                metadata["change_history"].append(change_entry)
                
                # Save updated metadata
                with open(metadata_path, 'w', encoding='utf-8') as f:
                    json.dump(metadata, f, indent=2, ensure_ascii=False)
                
                print(f"DEBUG: Updated metadata with change history")
            
            return True
            
        except Exception as e:
            print(f"DEBUG: Error saving code changes: {e}")
            return False

    
    def detect_mode(self, message: str, conversation_history: Optional[List[ConversationMessage]] = None) -> str:
        """
        Intelligently detect if the user is requesting Implementation Mode
        using multiple levels of detection:
        
        Level 1: Question Detection (Advisory)
        Level 2: Direct Command with Specific Value (Implementation)
        Level 3: Context from Conversation History (Implementation)
        Level 4: Keyword-based Detection (Fallback)
        
        Args:
            message: User's message
            conversation_history: Previous conversation for context
            
        Returns:
            'implementation' or 'advisory'
        """
        message_lower = message.lower().strip()
        
        # Level 1: Question Detection → Advisory Mode
        question_indicators = [
            # English
            "should i", "should we", "what", "which", "how", "why", "when",
            "suggest", "recommend", "advice", "better", "best", "good idea",
            "think about", "considering", "wondering",
            # Hindi/Hinglish
            "kya", "kaun sa", "kaise", "kyun", "kab",
            "सुझाव", "बेहतर", "अच्छा", "राय",
            "sujhav", "behtar", "achha", "raay",
            # Gujarati
            "શું", "કેવી રીતે", "સૂચન", "સારું"
        ]
        
        # Check for question indicators
        if any(indicator in message_lower for indicator in question_indicators):
            print(f"DEBUG: Question indicator detected → Advisory Mode")
            return "advisory"
        
        # Check if message ends with question mark
        if message_lower.endswith("?"):
            print(f"DEBUG: Question mark detected → Advisory Mode")
            return "advisory"
        
        # Level 2: Direct Command with Specific Value → Implementation Mode
        
        # Check for Hindi/Hinglish direct command patterns
        hindi_command_patterns = [
            "kr do", "kro", "kar do", "karo",
            "कर दो", "करो", "कर दें",
            "laga do", "lagao", "लगा दो", "लगाओ",
            "badal do", "badlo", "बदल दो", "बदलो",
            "remove kr", "delete kr", "हटा दो"
        ]
        
        if any(pattern in message_lower for pattern in hindi_command_patterns):
            print(f"DEBUG: Hindi/Hinglish command pattern detected → Implementation Mode")
            return "implementation"
        
        # Check for pattern: action + "to" + value (e.g., "change to red", "set to 20px")
        if " to " in message_lower:
            action_words = [
                "change", "set", "make", "update", "modify", "convert",
                "badal", "बदल", "laga", "लगा"
            ]
            if any(action in message_lower for action in action_words):
                print(f"DEBUG: Action + 'to' + value pattern detected → Implementation Mode")
                return "implementation"
        
        # Check for text replacement pattern: "X ka naam Y kr do" or "remove X, add Y"
        text_replacement_patterns = [
            " ka naam ", " ko ", " remove ", " delete ", " add ",
            "का नाम", "को", "हटा", "जोड़"
        ]
        
        if any(pattern in message_lower for pattern in text_replacement_patterns):
            # Check if there are specific names/values mentioned (proper nouns, capitalized words)
            import re
            # Look for capitalized words (likely names or specific values)
            capitalized_words = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', message)
            if len(capitalized_words) >= 1:  # At least one specific name/value
                print(f"DEBUG: Text replacement with specific values detected → Implementation Mode")
                return "implementation"
        
        # Check for specific color values
        color_values = [
            "red", "blue", "green", "yellow", "white", "black", "orange", "purple",
            "pink", "brown", "gray", "grey", "cyan", "magenta",
            "laal", "लाल", "neela", "नीला", "hara", "हरा", "peela", "पीला",
            "#", "rgb", "rgba", "hsl"
        ]
        has_color = any(color in message_lower for color in color_values)
        
        # Check for size/dimension values
        size_patterns = ["px", "em", "rem", "%", "vh", "vw", "pt"]
        has_size = any(size in message_lower for size in size_patterns)
        
        # Check for numeric values (e.g., "20", "100")
        import re
        has_number = bool(re.search(r'\d+', message_lower))
        
        # If message has specific values (color, size, or number) with action words
        if has_color or has_size:
            action_words_broad = [
                "change", "make", "set", "update", "kar", "कर", "badal", "बदल"
            ]
            if any(action in message_lower for action in action_words_broad):
                print(f"DEBUG: Specific value (color/size) with action detected → Implementation Mode")
                return "implementation"
        
        # Level 3: Context-Aware Detection using Conversation History
        if conversation_history and len(conversation_history) > 0:
            # Get last assistant message
            last_assistant_msg = None
            for msg in reversed(conversation_history):
                if msg.role == "assistant":
                    last_assistant_msg = msg
                    break
            
            if last_assistant_msg:
                last_content_lower = last_assistant_msg.content.lower()
                
                # Check if assistant gave a suggestion
                suggestion_indicators = ["suggest", "recommend", "सुझाव", "i'd suggest", "try"]
                gave_suggestion = any(indicator in last_content_lower for indicator in suggestion_indicators)
                
                if gave_suggestion:
                    # Check if user is confirming the suggestion
                    confirmation_words = [
                        # English
                        "ok", "okay", "yes", "yeah", "sure", "fine", "good", "great",
                        "do it", "go ahead", "proceed",
                        # Hindi/Hinglish
                        "ha", "haan", "हां", "thik", "theek", "ठीक", "sahi", "सही",
                        "kar do", "कर दो", "laga do", "लगा दो",
                        # Gujarati
                        "હા", "બરાબર"
                    ]
                    
                    if any(word in message_lower for word in confirmation_words):
                        print(f"DEBUG: Confirmation after suggestion detected → Implementation Mode")
                        return "implementation"
        
        # Level 4: Original Keyword-based Detection (Fallback)
        for trigger in self.IMPLEMENTATION_TRIGGERS:
            if trigger in message_lower:
                print(f"DEBUG: Trigger keyword '{trigger}' detected → Implementation Mode")
                return "implementation"
        
        # Default: Advisory Mode (safer to suggest than to implement without clarity)
        print(f"DEBUG: No clear implementation signal → Advisory Mode (safe default)")
        return "advisory"
    
    def build_conversation_context(
        self,
        message: str,
        conversation_history: List[ConversationMessage],
        current_code: Optional[str] = None,
        project_id: Optional[str] = None,
        folder_name: Optional[str] = None,
        auto_load_context: bool = True,
        current_file: Optional[str] = None,  # Currently active file in preview
        selected_element: Optional[SelectedElementInfo] = None  # NEW: Selected element info
    ) -> str:
        """
        Build the full conversation context for Groq
        
        Args:
            message: Current user message
            conversation_history: Previous messages
            current_code: Current code context if available
            project_id: Project ID to load saved files (if None, auto-loads latest)
            folder_name: Exact folder name to load files from
            auto_load_context: Whether to auto-load latest project if no project_id
            current_file: Currently active file in the preview (e.g., 'index.html')
            
        Returns:
            Formatted conversation string
        """
        context_parts = [self.system_prompt, "\n\n---\n\n"]
        
        # Add conversation history
        if conversation_history:
            context_parts.append("## Previous Conversation:\n\n")
            for msg in conversation_history[-10:]:  # Last 10 messages for context
                role = "User" if msg.role == "user" else "Assistant"
                context_parts.append(f"**{role}:** {msg.content}\n\n")
        
        # Smart project context loading
        metadata = None
        project_files = None
        
        if folder_name:
            # Load specific folder directly
            metadata = self.get_project_metadata(folder_name=folder_name)
            project_files = self.load_project_context(folder_name=folder_name)
            print(f"DEBUG: Loaded specific folder: {folder_name}")
        elif project_id:
            # Load specific project
            metadata = self.get_project_metadata(project_id=project_id)
            project_files = self.load_project_context(project_id=project_id)
            print(f"DEBUG: Loaded specific project: {project_id}")
        elif auto_load_context:
            # Auto-load latest project
            metadata = self.get_latest_project()
            if metadata:
                # Extract project_id from metadata
                loaded_project_id = metadata.get('project_id') or metadata.get('project_name')
                if loaded_project_id:
                    project_files = self.load_project_context(project_id=loaded_project_id)
                    print(f"DEBUG: Auto-loaded latest project: {loaded_project_id}")
        
        # Add project context if available
        if metadata and project_files:
            context_parts.append("## Current Project Context:\n\n")
            
            # Add metadata info
            if metadata.get('original_prompt'):
                context_parts.append(f"**Original Request:** {metadata['original_prompt']}\n\n")
            
            if metadata.get('created_at'):
                context_parts.append(f"**Created:** {metadata['created_at']}\n\n")
            
            # Add change history if exists
            if metadata.get('change_history') and len(metadata['change_history']) > 0:
                context_parts.append("**Recent Changes:**\n")
                for change in metadata['change_history'][-3:]:  # Last 3 changes
                    context_parts.append(f"- {change.get('description', 'No description')} ({change.get('timestamp', 'Unknown time')})\n")
                context_parts.append("\n")
            
            # HIGHLIGHT CURRENT FILE if specified
            if current_file and current_file in project_files:
                context_parts.append(f"## ⭐ CURRENTLY ACTIVE FILE IN PREVIEW: {current_file}\n\n")
                context_parts.append("**IMPORTANT:** When making changes, focus ONLY on this file unless explicitly asked otherwise.\n\n")
                
                # Show current file content prominently
                current_file_content = project_files[current_file]
                # Pretty print HTML for better readability
                try:
                    from bs4 import BeautifulSoup
                    if current_file.endswith('.html'):
                        soup = BeautifulSoup(current_file_content, 'html.parser')
                        pretty_content = soup.prettify()
                        display_content = pretty_content if len(pretty_content) < 8000 else pretty_content[:8000] + "\n... (truncated)"
                    else:
                        display_content = current_file_content if len(current_file_content) < 8000 else current_file_content[:8000] + "\n... (truncated)"
                except:
                    display_content = current_file_content if len(current_file_content) < 8000 else current_file_content[:8000] + "\n... (truncated)"
                
                context_parts.append(f"### Content of {current_file}:\n```html\n{display_content}\n```\n\n")
                
                # Add other files as reference
                context_parts.append("### Other Project Files (for reference only):\n\n")
                for filename, content in project_files.items():
                    if filename != current_file:
                        # Show only first 1000 chars of other files
                        display_content = content if len(content) < 1000 else content[:1000] + "\n... (truncated)"
                        context_parts.append(f"**{filename}** ({len(content)} chars)\n")
            else:
                # No current file specified - show all files
                context_parts.append("**Project Files:**\n\n")
                for filename, content in project_files.items():
                    # Truncate very large files
                    display_content = content if len(content) < 5000 else content[:5000] + "\n... (truncated)"
                    context_parts.append(f"### {filename}:\n```\n{display_content}\n```\n\n")
            
            print(f"DEBUG: Added {len(project_files)} project files to context")
        
        # Fallback to current_code if no project context
        elif current_code:
            context_parts.append(f"## Current Code:\n\n```\n{current_code}\n```\n\n")
        
        # ADD SELECTED ELEMENT CONTEXT if available
        if selected_element:
            context_parts.append("\n## 🎯 SELECTED ELEMENT (User clicked on this element):\n\n")
            context_parts.append(f"**Selector:** `{selected_element.selector}`\n")
            context_parts.append(f"**Tag:** `<{selected_element.tag_name}>`\n")
            
            if selected_element.inner_text:
                text_preview = selected_element.inner_text[:100] + "..." if len(selected_element.inner_text) > 100 else selected_element.inner_text
                context_parts.append(f"**Text Content:** \"{text_preview}\"\n")
            
            if selected_element.current_styles:
                context_parts.append("**Current Styles:**\n")
                for prop, val in selected_element.current_styles.items():
                    context_parts.append(f"  - {prop}: {val}\n")
            
            if selected_element.attributes:
                context_parts.append("**Attributes:**\n")
                for attr, val in selected_element.attributes.items():
                    context_parts.append(f"  - {attr}=\"{val}\"\n")
            
            if selected_element.html_snippet:
                snippet = selected_element.html_snippet[:500] + "..." if len(selected_element.html_snippet) > 500 else selected_element.html_snippet
                context_parts.append(f"\n**HTML Snippet:**\n```html\n{snippet}\n```\n")
            
            if selected_element.file_name:
                context_parts.append(f"\n**File:** {selected_element.file_name}")
                if selected_element.position_in_file:
                    context_parts.append(f" (Lines {selected_element.position_in_file.get('start', '?')}-{selected_element.position_in_file.get('end', '?')})")
                context_parts.append("\n")
            
            context_parts.append("\n**⚠️ IMPORTANT:** When user says 'isko', 'this', 'ye element', 'iska' - they mean THIS SELECTED ELEMENT.\n")
            context_parts.append("Use the provided selector or match the HTML snippet to target this specific element.\n\n")
        
        # Add current message
        context_parts.append(f"## Current User Message:\n\n{message}\n\n")
        
        # Add mode-specific instructions
        detected_mode = self.detect_mode(message)
        if detected_mode == "implementation":
            context_parts.append(
                "**MODE: IMPLEMENTATION** - The user has requested to apply a change. "
                "Provide the structured JSON response as specified in Phase 2.\n"
            )
        else:
            context_parts.append(
                "**MODE: ADVISORY** - Provide conversational advice only. "
                "Do NOT output any code or JSON structures.\n"
            )
        
        return "".join(context_parts)
    
    def parse_implementation_response(self, response_text: str) -> Optional[CodeChangeAction]:
        """
        Parse JSON from Implementation Mode response
        
        Args:
            response_text: Raw response from Gemini
            
        Returns:
            CodeChangeAction if valid JSON found, None otherwise
        """
        try:
            # Try to find JSON in the response
            json_match = re.search(r'\{[\s\S]*\}', response_text)
            if not json_match:
                return None
            
            json_str = json_match.group(0)
            data = json.loads(json_str)
            
            # Validate structure
            if data.get("action") != "apply_change":
                return None
            
            if "target_element" not in data or "change_details" not in data:
                return None
            
            # Create CodeChangeAction
            change_details = CodeChangeDetails(**data["change_details"])
            code_change = CodeChangeAction(
                action=data["action"],
                target_element=data["target_element"],
                change_details=change_details
            )
            
            return code_change
            
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            print(f"Error parsing implementation response: {e}")
            return None
    
    async def process_message(
        self,
        message: str,
        conversation_history: List[ConversationMessage],
        current_code: Optional[str] = None,
        project_id: Optional[str] = None,
        folder_name: Optional[str] = None,
        auto_load_context: bool = True,
        current_file: Optional[str] = None,  # Currently open file in preview
        selected_element: Optional[SelectedElementInfo] = None  # Selected element info
    ) -> Tuple[str, str, Optional[CodeChangeAction], Optional[str], Optional[List[str]], Optional[Dict[str, str]], Optional[Dict], Optional[Dict], Optional[List], Optional[Dict], Optional[Dict], Optional[Dict], Optional[List[Dict[str, Any]]]]:
        """
        Process a user message and generate response with enhanced suggestions
        
        Args:
            message: User's message
            conversation_history: Previous conversation
            current_code: Current code context
            project_id: Project ID to load saved files (auto-loads latest if None)
            folder_name: Exact folder name to use
            auto_load_context: Whether to auto-load latest project
            
        Returns:
            Tuple of (mode, response_text, code_change_action, project_id, updated_files, file_contents,
                     project_analysis, multi_options, proactive_suggestions, industry_recommendations)
        """
        # Detect mode with conversation context
        mode = self.detect_mode(message, conversation_history)
        
        # DEBUG: Log current file
        if current_file:
            print(f"DEBUG: ⭐ ACTIVE PAGE IN PREVIEW: {current_file}")
        else:
            print("DEBUG: ⚠️ No current_file specified - will modify all matching files")
        
        # Determine which project to use
        active_project_id = project_id
        metadata = None
        project_files = None
        
        if not active_project_id and auto_load_context:
            # Get latest project metadata to extract project_id
            latest_metadata = self.get_latest_project()
            if latest_metadata:
                active_project_id = latest_metadata.get('project_id') or latest_metadata.get('project_name')
                metadata = latest_metadata
                print(f"DEBUG: Using auto-loaded project: {active_project_id}")
        
        # Load project files for analysis
        if folder_name:
            project_files = self.load_project_context(folder_name=folder_name)
            if not metadata:
                metadata = self.get_project_metadata(folder_name=folder_name)
        elif active_project_id:
            project_files = self.load_project_context(project_id=active_project_id)
            if not metadata:
                metadata = self.get_project_metadata(project_id=active_project_id)
        
        # Initialize enhanced response data
        project_analysis_data = None
        multi_options_data = None
        proactive_suggestions_data = None
        industry_recommendations_data = None
        
        # ENHANCED ADVISORY MODE
        if mode == "advisory":
            print("DEBUG: Enhanced Advisory Mode activated")
            
            # 1. Analyze project (if files available)
            if project_files:
                print(f"DEBUG: Analyzing project with {len(project_files)} files")
                project_analysis_data = project_analyzer.analyze_project(project_files, metadata)
                print(f"DEBUG: Project analysis complete. Scores - Accessibility: {project_analysis_data['accessibility']['score']}, Performance: {project_analysis_data['performance']['performance_score']}, SEO: {project_analysis_data['seo']['score']}")
            
            # 2. Generate multi-option suggestions
            context_data = {
                "project_files": project_files,
                "metadata": metadata,
                "conversation_history": conversation_history
            }
            
            suggestions = suggestion_engine.generate_multi_option_suggestions(
                message,
                context_data,
                project_analysis_data
            )
            
            if suggestions:
                print(f"DEBUG: Generated {len(suggestions)} suggestion options")
                multi_options_data = {
                    "question": message,
                    "options": suggestions,
                    "recommended_option": 1,  # Default to first option
                    "recommendation_reason": "Best balance of impact and effort"
                }
            
            # 3. Generate proactive suggestions (if project analysis available)
            if project_analysis_data:
                proactive_suggestions_data = self._generate_proactive_suggestions(project_analysis_data)
                print(f"DEBUG: Generated {len(proactive_suggestions_data)} proactive suggestions")
            
            # 4. Get industry-specific recommendations
            if metadata and metadata.get('original_prompt'):
                # Try to detect business type from metadata
                business_type = self._detect_business_type(metadata)
                if business_type:
                    industry_recommendations_data = industry_rules.get_industry_recommendations(
                        business_type,
                        project_analysis_data
                    )
                    print(f"DEBUG: Generated industry recommendations for: {business_type}")
        
        # Build context with auto-loading
        context = self.build_conversation_context(
            message, 
            conversation_history, 
            current_code, 
            active_project_id,
            folder_name,
            auto_load_context,
            current_file,  # Pass the current file parameter
            selected_element  # NEW: Pass selected element info
        )
        
        # Add analysis context to prompt if available
        if mode == "advisory" and project_analysis_data:
            context += f"\n\n## Project Health Analysis:\n"
            context += f"- Accessibility Score: {project_analysis_data['accessibility']['score']}/100 (WCAG {project_analysis_data['accessibility']['wcag_level']})\n"
            context += f"- Performance Score: {project_analysis_data['performance']['performance_score']}/100\n"
            context += f"- SEO Score: {project_analysis_data['seo']['score']}/100\n"
            context += f"- Code Quality Score: {project_analysis_data['code_quality']['score']}/100\n"
        
        
        # Generate response using Groq
        chat_completion = self.client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": self.system_prompt
                },
                {
                    "role": "user",
                    "content": context
                }
            ],
            model=self.model_name,
            temperature=0.7,
            max_tokens=2048
        )
        response_text = chat_completion.choices[0].message.content
        
        # Parse implementation response if in implementation mode
        code_change = None
        updated_files = None
        file_contents = None
        
        if mode == "implementation":
            code_change = self.parse_implementation_response(response_text)
            
            if code_change:
                print(f"DEBUG: Implementation mode activated with change: {code_change}")
                
                # Get correct folder name from metadata
                actual_folder_name = folder_name
                if not actual_folder_name and metadata:
                    actual_folder_name = metadata.get('project_name') or metadata.get('project_path', '').split('/')[-1]
                if not actual_folder_name:
                    actual_folder_name = active_project_id
                
                print(f"DEBUG: Using folder name: {actual_folder_name}")
                
                # Execute the code change
                try:
                    updated_files, file_contents, execution_steps = self._apply_code_changes(
                        code_change,
                        project_files,
                        actual_folder_name,
                        metadata,
                        current_file,  # Limit changes to current file
                        selected_element  # Pass selected element for exact targeting
                    )
                    
                    # Build selected element context for response
                    selected_element_context = None
                    code_highlight_info = None
                    if selected_element:
                        selected_element_context = {
                            "selector": selected_element.selector,
                            "tag_name": selected_element.tag_name,
                            "was_modified": True
                        }
                        if selected_element.position_in_file:
                            code_highlight_info = {
                                "file": selected_element.file_name or current_file,
                                "start_line": selected_element.position_in_file.get('start'),
                                "end_line": selected_element.position_in_file.get('end'),
                                "selector": selected_element.selector
                            }
                    
                    if updated_files:
                        print(f"DEBUG: Successfully updated {len(updated_files)} files: {updated_files}")
                        
                        # Generate concise success message based on change type
                        if code_change.change_details.old_text and code_change.change_details.new_text:
                            success_msg = f"✅ Text change kar diya hai!"
                        elif code_change.change_details.css_property:
                            success_msg = f"✅ {code_change.target_element} ka {code_change.change_details.css_property} change kar diya!"
                        else:
                            success_msg = "✅ Changes apply kar diye hain!"
                        
                        return mode, success_msg, code_change, active_project_id, updated_files, file_contents, None, None, None, None, selected_element_context, code_highlight_info, execution_steps
                    else:
                        print("DEBUG: No files were updated")
                        return mode, "❌ Changes apply nahi ho paye. Please try again.", code_change, active_project_id, None, None, None, None, None, None, selected_element_context, None, execution_steps
                        
                except Exception as e:
                    print(f"DEBUG: Error applying changes: {e}")
                    import traceback
                    traceback.print_exc()
                    return mode, f"Error applying changes: {str(e)}", code_change, active_project_id, None, None, None, None, None, None, None, None, None
            else:
                # If we couldn't parse JSON, fall back to advisory mode
                print("DEBUG: Could not parse implementation JSON, falling back to advisory")
                mode = "advisory"
        
        return mode, response_text, code_change, None, None, None, project_analysis_data, multi_options_data, proactive_suggestions_data, industry_recommendations_data, None, None, None
    
    def _generate_proactive_suggestions(self, project_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate proactive suggestions based on project analysis"""
        suggestions = []
        
        # Accessibility suggestions
        if project_analysis['accessibility']['score'] < 80:
            for issue in project_analysis['accessibility']['critical_issues'][:3]:  # Top 3
                suggestions.append({
                    "category": "Accessibility",
                    "priority": "Critical",
                    "title": issue['issue'],
                    "description": issue['fix'],
                    "impact": f"Improve WCAG compliance to {project_analysis['accessibility']['wcag_level']} level",
                    "effort": "Low",
                    "auto_fixable": True
                })
        
        # Performance suggestions
        for rec in project_analysis['performance']['recommendations'][:2]:  # Top 2
            suggestions.append({
                "category": "Performance",
                "priority": rec['priority'].capitalize(),
                "title": rec['issue'],
                "description": rec['suggestion'],
                "impact": rec.get('potential_savings', 'Improved load time'),
                "effort": "Low" if rec['priority'] == "low" else "Medium",
                "auto_fixable": False
            })
        
        # SEO suggestions
        if project_analysis['seo']['score'] < 80:
            for issue in project_analysis['seo']['issues'][:2]:  # Top 2
                if issue['severity'] == 'critical':
                    suggestions.append({
                        "category": "SEO",
                        "priority": "High",
                        "title": issue['issue'],
                        "description": issue['recommendation'],
                        "impact": "Better search engine ranking",
                        "effort": "Low",
                        "auto_fixable": True
                    })
        
        return suggestions[:5]  # Return top 5 suggestions
    
    def _detect_business_type(self, metadata: Dict[str, Any]) -> Optional[str]:
        """Detect business type from metadata"""
        prompt = metadata.get('original_prompt', '').lower()
        
        # Simple keyword matching (can be enhanced with ML)
        if any(word in prompt for word in ['music', 'audio', 'song', 'playlist', 'streaming']):
            return 'music'
        elif any(word in prompt for word in ['shop', 'store', 'ecommerce', 'e-commerce', 'product', 'cart']):
            return 'ecommerce'
        elif any(word in prompt for word in ['saas', 'software', 'app', 'dashboard', 'subscription']):
            return 'saas'
        elif any(word in prompt for word in ['portfolio', 'resume', 'cv', 'designer', 'developer']):
            return 'portfolio'
        elif any(word in prompt for word in ['restaurant', 'food', 'menu', 'cafe', 'dining']):
            return 'restaurant'
        
        return None
    
    def _apply_code_changes(
        self,
        code_change: CodeChangeAction,
        project_files: Optional[Dict[str, str]],
        folder_name: str,
        metadata: Optional[Dict[str, Any]],
        current_file: Optional[str] = None,  # Limit changes to this file only
        selected_element: Optional[SelectedElementInfo] = None  # Use exact selector from user click
    ) -> Tuple[Optional[List[str]], Optional[Dict[str, str]], Optional[List[Dict[str, Any]]]]:
        """
        Apply code changes to project files
        
        If current_file is specified, only modify that file (e.g., 'about.html')
        
        Args:
            code_change: Parsed code change action
            project_files: Dictionary of filename -> content
            folder_name: Project folder name
            metadata: Project metadata
            
        Returns:
            Tuple of (updated_files_list, updated_file_contents_dict, execution_steps)
        """
        # Initialize execution steps for UI display
        execution_steps = []
        step_counter = 1
        
        # Step 1: Analyzing request
        execution_steps.append({
            "step_number": step_counter,
            "step_type": "thinking",
            "title": "Analyzing your request",
            "description": f"Understanding what changes to make to {code_change.target_element}",
            "status": "completed"
        })
        step_counter += 1
        
        if not project_files:
            print("DEBUG: No project files available")
            return None, None, execution_steps
        
        change_details = code_change.change_details
        target_element = code_change.target_element
        
        # Auto-detect removal intent from justification if element_to_remove not set
        if not change_details.element_to_remove and change_details.justification:
            justification_lower = change_details.justification.lower()
            removal_keywords = ['remov', 'delet', 'hata', 'nikaal', 'removing', 'deleting']
            
            if any(keyword in justification_lower for keyword in removal_keywords):
                # Detect which element to remove from justification
                if 'first' in justification_lower or 'pehla' in justification_lower or 'pehli' in justification_lower:
                    change_details.element_to_remove = 'first'
                    print("DEBUG: Auto-detected removal: first")
                elif 'last' in justification_lower or 'aakhri' in justification_lower or 'aakhir' in justification_lower:
                    change_details.element_to_remove = 'last'
                    print("DEBUG: Auto-detected removal: last")
                elif any(f'{i}' in justification_lower for i in range(1, 20)):
                    # Find the number
                    import re
                    nums = re.findall(r'\d+', justification_lower)
                    if nums:
                        change_details.element_to_remove = nums[0]
                        print(f"DEBUG: Auto-detected removal by index: {nums[0]}")
                else:
                    # Default to first if removal keywords found but no position specified
                    change_details.element_to_remove = 'first'
                    print("DEBUG: Auto-detected removal: first (default)")
        
        
        updated_files = []
        file_contents = {}
        
        # Determine change type
        if change_details.old_text and change_details.new_text:
            # TEXT REPLACEMENT
            print(f"DEBUG: Applying text change: '{change_details.old_text}' -> '{change_details.new_text}'")
            
            # Add step for text replacement
            execution_steps.append({
                "step_number": step_counter,
                "step_type": "modify",
                "title": f"Replacing text content",
                "description": f"'{change_details.old_text[:30]}...' → '{change_details.new_text[:30]}...'",
                "status": "in_progress"
            })
            step_counter += 1
            
            if current_file:
                print(f"DEBUG: Limiting changes to current file: {current_file}")
            
            text_found = False
            for filename, content in project_files.items():
                # Skip if current_file is specified and this isn't it
                if current_file and filename != current_file:
                    continue
                    
                if filename.endswith('.html'):
                    # Try exact match first
                    if change_details.old_text in content:
                        # Replace text
                        new_content = content.replace(change_details.old_text, change_details.new_text)
                        
                        # Save to file
                        file_path = self._get_file_path(folder_name, filename)
                        with open(file_path, 'w', encoding='utf-8') as f:
                            f.write(new_content)
                        
                        updated_files.append(filename)
                        file_contents[filename] = new_content
                        text_found = True
                        print(f"DEBUG: ✅ Updated {filename} with text replacement")
                    else:
                        # Try case-insensitive match
                        import re
                        pattern = re.compile(re.escape(change_details.old_text), re.IGNORECASE)
                        if pattern.search(content):
                            new_content = pattern.sub(change_details.new_text, content)
                            
                            # Save to file
                            file_path = self._get_file_path(folder_name, filename)
                            with open(file_path, 'w', encoding='utf-8') as f:
                                f.write(new_content)
                            
                            updated_files.append(filename)
                            file_contents[filename] = new_content
                            text_found = True
                            print(f"DEBUG: ✅ Updated {filename} with case-insensitive text replacement")
            
            if not text_found:
                print(f"DEBUG: ❌ Text '{change_details.old_text}' not found in {current_file or 'any HTML file'}")
                print(f"DEBUG: Available files checked: {[f for f in project_files.keys() if f.endswith('.html')]}")
                # Add error step
                execution_steps.append({
                    "step_number": step_counter,
                    "step_type": "error",
                    "title": "Text not found",
                    "description": f"Could not find '{change_details.old_text}' in the file",
                    "status": "error"
                })
                # Return empty to indicate no changes made
                return [], {}, execution_steps
        
        elif change_details.css_property and change_details.new_value:
            # CSS PROPERTY CHANGE - Add inline styles to HTML elements
            scope = getattr(code_change, 'scope', 'single')  # Default to single
            
            # Add step for CSS change
            execution_steps.append({
                "step_number": step_counter,
                "step_type": "modify",
                "title": f"Updating {change_details.css_property}",
                "description": f"Setting {target_element} {change_details.css_property} to {change_details.new_value}",
                "status": "in_progress"
            })
            step_counter += 1
            
            # 🎯 PRIORITY: Use selected_element's exact selector if available
            use_exact_selector = False
            exact_selector = None
            if selected_element and selected_element.selector:
                exact_selector = selected_element.selector
                use_exact_selector = True
                print(f"DEBUG: 🎯 Using EXACT selector from selected element: {exact_selector}")
            
            print(f"DEBUG: Applying CSS change: {target_element} {{ {change_details.css_property}: {change_details.new_value}; }} (scope: {scope})")
            
            for filename, content in project_files.items():
                # Skip if current_file is specified and this isn't it (unless scope is 'all_files')
                if current_file and filename != current_file and scope != 'all_files':
                    print(f"DEBUG: Skipping {filename} (current file is {current_file})")
                    continue
                    
                if filename.endswith('.html'):
                    import re
                    
                    new_content = content
                    changes_made = False
                    
                    # 🎯 If exact selector is available, use BeautifulSoup for precise targeting
                    if use_exact_selector and exact_selector:
                        try:
                            from bs4 import BeautifulSoup
                            soup = BeautifulSoup(content, 'html.parser')
                            
                            # STRATEGY 1: Use html_snippet to find exact element (MOST RELIABLE)
                            if selected_element and selected_element.html_snippet:
                                snippet = selected_element.html_snippet.strip()
                                # Parse the snippet to get key identifying info
                                snippet_soup = BeautifulSoup(snippet, 'html.parser')
                                snippet_elem = snippet_soup.find()
                                
                                if snippet_elem:
                                    snippet_tag = snippet_elem.name
                                    snippet_text = snippet_elem.get_text(strip=True)[:50]  # First 50 chars
                                    snippet_classes = snippet_elem.get('class', [])
                                    
                                    print(f"DEBUG: Looking for element matching: tag={snippet_tag}, text='{snippet_text}', classes={snippet_classes[:3]}")
                                    
                                    # Find by tag + text content (most reliable for buttons/links)
                                    if snippet_text:
                                        # Find all elements with same tag
                                        candidates = soup.find_all(snippet_tag)
                                        for candidate in candidates:
                                            candidate_text = candidate.get_text(strip=True)[:50]
                                            # Match by text content
                                            if candidate_text.lower() == snippet_text.lower():
                                                elements = [candidate]
                                                print(f"DEBUG: ✅ Found exact element by text match: '{candidate_text}'")
                                                break
                                    
                                    # If no text match, try by classes
                                    if not elements and snippet_classes:
                                        # Find element with same tag and at least 2 matching classes
                                        for candidate in soup.find_all(snippet_tag):
                                            candidate_classes = candidate.get('class', [])
                                            matching_classes = set(snippet_classes) & set(candidate_classes)
                                            if len(matching_classes) >= 2:
                                                elements = [candidate]
                                                print(f"DEBUG: ✅ Found element by class match: {matching_classes}")
                                                break
                            
                            # STRATEGY 2: Try simplified CSS selector
                            if not elements:
                                # Clean up the selector (remove pseudo-classes like :hover, :nth-of-type)
                                clean_selector = re.sub(r':[a-zA-Z-]+(\([^)]*\))?', '', exact_selector)
                                # Remove escaped characters
                                clean_selector = clean_selector.replace('\\:', ':').replace('\\/', '/')
                                # Remove :nth-of-type and similar
                                clean_selector = re.sub(r'\([^)]*\)', '', clean_selector)
                                clean_selector = clean_selector.strip()
                                
                                print(f"DEBUG: Trying cleaned selector: {clean_selector}")
                                
                                try:
                                    elements = soup.select(clean_selector)
                                except Exception as sel_err:
                                    print(f"DEBUG: Selector failed: {sel_err}")
                            
                            # STRATEGY 3: Extract tag and key class from selector
                            if not elements:
                                parts = clean_selector.split('>')
                                if len(parts) > 0:
                                    last_part = parts[-1].strip()
                                    # Extract tag and first class
                                    tag_match = re.match(r'^([a-z]+)', last_part)
                                    class_match = re.search(r'\.([a-zA-Z0-9_-]+)', last_part)
                                    
                                    if tag_match:
                                        target_tag = tag_match.group(1)
                                        if class_match:
                                            target_class = class_match.group(1)
                                            elements = soup.find_all(target_tag, class_=lambda x: x and target_class in x)
                                            print(f"DEBUG: Found {len(elements)} elements by tag.class: {target_tag}.{target_class}")
                                        else:
                                            # Just use tag from last part
                                            elements = soup.find_all(target_tag, limit=1)
                            
                            if elements:
                                for elem in elements:
                                    # Update/add style attribute
                                    existing_style = elem.get('style', '')
                                    
                                    # Remove existing property if present
                                    prop_pattern = re.escape(change_details.css_property) + r'\s*:[^;]+;?'
                                    existing_style = re.sub(prop_pattern, '', existing_style).strip()
                                    
                                    # Add new property
                                    if existing_style and not existing_style.endswith(';'):
                                        existing_style += ';'
                                    new_style = f"{existing_style} {change_details.css_property}: {change_details.new_value};".strip()
                                    
                                    elem['style'] = new_style
                                    changes_made = True
                                    print(f"DEBUG: ✅ Applied style to exact element: {elem.name}")
                                    
                                    if scope == 'single':
                                        break  # Only first element
                                
                                if changes_made:
                                    new_content = str(soup)
                            else:
                                print(f"DEBUG: ⚠️ Exact selector found no elements, falling back to tag-based matching")
                                use_exact_selector = False  # Fall back to regex approach
                                
                        except Exception as e:
                            print(f"DEBUG: Error with exact selector, falling back to regex: {e}")
                            use_exact_selector = False
                    
                    # Fallback: Generic element matching (original regex approach)
                    if not use_exact_selector or not changes_made:
                        # Generic element handler for any HTML element
                        elements_to_match = [target_element]
                        
                        # Parse class-based selectors like "p.text-lg" or "div.card.featured"
                        if '.' in target_element and not target_element.startswith('.'):
                            # e.g., "p.text-lg" -> tag="p", classes=["text-lg"]
                            parts = target_element.split('.')
                            base_tag = parts[0]
                            classes = parts[1:]
                            
                            # Build regex pattern that matches tag with these classes
                            # Pattern: <p[^>]*class="[^"]*text-lg[^"]*"[^>]*>
                            if classes:
                                class_pattern = '[^"]*'.join(classes)
                                elements_to_match = [f'{base_tag}[^>]*class="[^"]*{class_pattern}[^"]*"']
                                print(f"DEBUG: Parsed selector: tag={base_tag}, classes={classes}")
                        elif target_element.startswith('.'):
                            # Just a class like ".text-lg" - match any element with that class
                            class_name = target_element[1:]
                            elements_to_match = [f'[a-z][a-z0-9]*[^>]*class="[^"]*{class_name}[^"]*"']
                            print(f"DEBUG: Class-only selector: {class_name}")
                        
                        # Expand element types (for generic names)
                        elif target_element in ['button', 'btn']:
                            elements_to_match = ['button', 'a[^>]*class="[^"]*btn']
                        elif target_element in ['heading', 'title']:
                            elements_to_match = ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']
                        elif target_element in ['text', 'paragraph']:
                            elements_to_match = ['p']
                        elif target_element in ['link', 'anchor']:
                            elements_to_match = ['a']
                        elif target_element in ['image', 'img', 'photo']:
                            elements_to_match = ['img']
                        elif target_element in ['card', 'box']:
                            elements_to_match = ['div[^>]*class="[^"]*card', 'div[^>]*class="[^"]*box']
                        
                        for elem in elements_to_match:
                            # Pattern to find elements
                            if '[' in elem:  # Complex pattern
                                pattern = rf'<{elem}([^>]*?)>'
                            else:
                                pattern = rf'<{elem}([^>]*?)>'
                            
                            def add_or_update_style(match, apply_all=scope=='all'):
                                nonlocal changes_made
                                attrs = match.group(1)
                                elem_tag = elem.split('[')[0]  # Get base tag
                                
                                # Check if style attribute exists
                                style_match = re.search(r'style="([^"]*)"', attrs)
                                
                                if style_match:
                                    # Update existing style
                                    existing_style = style_match.group(1)
                                    # Remove existing property if present
                                    prop_pattern = re.escape(change_details.css_property) + r'\s*:[^;]+;?'
                                    existing_style = re.sub(prop_pattern, '', existing_style).strip()
                                    # Add new property
                                    new_style = f"{existing_style}; {change_details.css_property}: {change_details.new_value};" if existing_style else f"{change_details.css_property}: {change_details.new_value};"
                                    new_attrs = attrs.replace(style_match.group(0), f'style="{new_style}"')
                                else:
                                    # Add new style attribute
                                    new_attrs = f'{attrs} style="{change_details.css_property}: {change_details.new_value};"'
                                
                                changes_made = True
                                return f'<{elem_tag}{new_attrs}>'
                            
                            if scope == 'single':
                                # Only replace first occurrence
                                match = re.search(pattern, new_content)
                                if match:
                                    replacement = add_or_update_style(match)
                                    new_content = new_content[:match.start()] + replacement + new_content[match.end():]
                            else:
                                # Replace all occurrences
                                new_content = re.sub(pattern, lambda m: add_or_update_style(m), new_content)
                    
                    if changes_made and new_content != content:
                        file_path = self._get_file_path(folder_name, filename)
                        with open(file_path, 'w', encoding='utf-8') as f:
                            f.write(new_content)
                        
                        updated_files.append(filename)
                        file_contents[filename] = new_content
                        scope_text = "all elements" if scope == 'all' else "element"
                        print(f"DEBUG: ✅ Updated {filename} - {target_element} {scope_text} styled")
        elif change_details.html_to_add and change_details.insert_position:
            # HTML ELEMENT ADDITION using BeautifulSoup for proper parsing
            print(f"DEBUG: Adding HTML element to {target_element} at position: {change_details.insert_position}")
            
            for filename, content in project_files.items():
                # Skip if current_file is specified and this isn't it
                if current_file and filename != current_file:
                    continue
                    
                if filename.endswith('.html'):
                    try:
                        from bs4 import BeautifulSoup
                        
                        soup = BeautifulSoup(content, 'html.parser')
                        container = None
                        
                        # Find the target container
                        if target_element == 'grid':
                            # Find div with 'grid' in class
                            container = soup.find('div', class_=lambda x: x and 'grid' in x)
                        elif target_element == 'gallery':
                            # Find gallery or grid container
                            container = soup.find('div', class_=lambda x: x and ('gallery' in x or 'grid' in x))
                        elif target_element in ['div', 'section', 'main', 'article', 'header', 'footer', 'nav']:
                            # Find by tag name (get the main content one)
                            containers = soup.find_all(target_element)
                            # Prefer containers with grid/flex classes or more children
                            for c in containers:
                                if c.get('class') and any('grid' in cls or 'flex' in cls for cls in c.get('class', [])):
                                    container = c
                                    break
                            if not container and containers:
                                container = containers[0]
                        else:
                            # Try to find element with matching class
                            container = soup.find(class_=lambda x: x and target_element in str(x))
                        
                        if container:
                            # Parse the HTML to add
                            new_element = BeautifulSoup(change_details.html_to_add, 'html.parser')
                            
                            if change_details.insert_position == 'inside_end':
                                container.append(new_element)
                            elif change_details.insert_position == 'inside_start':
                                container.insert(0, new_element)
                            elif change_details.insert_position == 'before':
                                container.insert_before(new_element)
                            elif change_details.insert_position == 'after':
                                container.insert_after(new_element)
                            else:
                                container.append(new_element)
                            
                            # Convert back to string (minified)
                            new_content = str(soup)
                            
                            if new_content != content:
                                file_path = self._get_file_path(folder_name, filename)
                                with open(file_path, 'w', encoding='utf-8') as f:
                                    f.write(new_content)
                                
                                updated_files.append(filename)
                                file_contents[filename] = new_content
                                print(f"DEBUG: ✅ Added HTML element to {filename} in {target_element}")
                        else:
                            print(f"DEBUG: ❌ Could not find container '{target_element}' in {filename}")
                            
                    except ImportError:
                        print("DEBUG: ❌ BeautifulSoup not installed, cannot add HTML elements")
                    except Exception as e:
                        print(f"DEBUG: ❌ Error adding HTML: {str(e)}")
        
        elif change_details.element_to_remove:
            # HTML ELEMENT REMOVAL using BeautifulSoup
            print(f"DEBUG: Removing element: {change_details.element_to_remove}")
            scope = getattr(code_change, 'scope', 'single')
            
            for filename, content in project_files.items():
                # Skip if current_file is specified and this isn't it
                if current_file and filename != current_file:
                    continue
                    
                if filename.endswith('.html'):
                    try:
                        from bs4 import BeautifulSoup
                        
                        soup = BeautifulSoup(content, 'html.parser')
                        elements_to_remove = []
                        removal_target = change_details.element_to_remove.lower()
                        
                        # Normalize target_element (handle formats like 'div.glass')
                        normalized_target = target_element.lower()
                        if '.' in normalized_target:
                            # It's a CSS selector like 'div.glass' - extract class
                            parts = normalized_target.split('.')
                            normalized_target = 'grid'  # Default to grid for class-based selectors
                        
                        # If target is a specific element class, use grid as container
                        if normalized_target in ['glass', 'card', 'box', 'photo', 'image', 'div']:
                            normalized_target = 'grid'
                        
                        # Find elements to remove based on description
                        if removal_target in ['last', 'last photo', 'last image', 'last card', 'aakhri', 'last wala']:
                            # Remove last element of type (in container)
                            if normalized_target == 'grid' or normalized_target == 'gallery':
                                container = soup.find('div', class_=lambda x: x and 'grid' in x)
                                if container:
                                    children = container.find_all('div', recursive=False)
                                    if children:
                                        elements_to_remove.append(children[-1])
                            else:
                                # Find last of target element type
                                all_elements = soup.find_all(normalized_target)
                                if all_elements:
                                    elements_to_remove.append(all_elements[-1])
                        
                        elif removal_target in ['first', 'first photo', 'first image', 'first card', 'pehla', 'first wala']:
                            # Remove first element
                            if normalized_target == 'grid' or normalized_target == 'gallery':
                                container = soup.find('div', class_=lambda x: x and 'grid' in x)
                                if container:
                                    children = container.find_all('div', recursive=False)
                                    if children:
                                        elements_to_remove.append(children[0])
                            else:
                                all_elements = soup.find_all(normalized_target)
                                if all_elements:
                                    elements_to_remove.append(all_elements[0])
                        
                        elif removal_target.isdigit():
                            # Remove by index (1-based)
                            index = int(removal_target) - 1
                            if normalized_target == 'grid' or normalized_target == 'gallery':
                                container = soup.find('div', class_=lambda x: x and 'grid' in x)
                                if container:
                                    children = container.find_all('div', recursive=False)
                                    if 0 <= index < len(children):
                                        elements_to_remove.append(children[index])
                            else:
                                all_elements = soup.find_all(normalized_target)
                                if 0 <= index < len(all_elements):
                                    elements_to_remove.append(all_elements[index])
                        
                        elif scope == 'all':
                            # Remove all matching elements
                            if normalized_target in ['photo', 'image', 'img']:
                                elements_to_remove = soup.find_all('img')
                            elif normalized_target in ['card', 'box']:
                                elements_to_remove = soup.find_all('div', class_=lambda x: x and ('card' in x or 'box' in x))
                            else:
                                elements_to_remove = soup.find_all(normalized_target)
                        
                        else:
                            # Try to find by text or class
                            # Look for elements containing the text
                            for elem in soup.find_all(True):
                                if removal_target in elem.get_text().lower():
                                    elements_to_remove.append(elem.parent if elem.parent else elem)
                                    if scope == 'single':
                                        break
                        
                        # Remove found elements
                        removed_count = 0
                        for elem in elements_to_remove:
                            if elem:
                                elem.decompose()
                                removed_count += 1
                        
                        if removed_count > 0:
                            new_content = str(soup)
                            
                            file_path = self._get_file_path(folder_name, filename)
                            with open(file_path, 'w', encoding='utf-8') as f:
                                f.write(new_content)
                            
                            updated_files.append(filename)
                            file_contents[filename] = new_content
                            print(f"DEBUG: ✅ Removed {removed_count} element(s) from {filename}")
                        else:
                            print(f"DEBUG: ❌ Could not find element to remove: {removal_target}")
                            
                    except ImportError:
                        print("DEBUG: ❌ BeautifulSoup not installed, cannot remove HTML elements")
                    except Exception as e:
                        print(f"DEBUG: ❌ Error removing HTML: {str(e)}")
        
        elif change_details.html_attribute:
            # HTML ATTRIBUTE CHANGE
            print(f"DEBUG: Applying HTML attribute change: {target_element} {change_details.html_attribute}={change_details.new_value}")
            # TODO: Implement HTML attribute changes
        
        # Update metadata with change history
        if updated_files and metadata:
            self._update_metadata_history(folder_name, metadata, code_change, updated_files)
            
            # Add completion step
            execution_steps.append({
                "step_number": step_counter,
                "step_type": "complete",
                "title": f"Updated {len(updated_files)} file(s)",
                "description": f"Successfully applied changes to: {', '.join(updated_files)}",
                "status": "completed"
            })
        
        return updated_files if updated_files else None, file_contents if file_contents else None, execution_steps
    
    def _update_css_property(
        self,
        css_content: str,
        selector: str,
        property_name: str,
        property_value: str
    ) -> str:
        """Update or add a CSS property for a selector"""
        import re
        
        # Check if selector exists
        selector_pattern = re.escape(selector) + r'\s*\{([^}]*)\}'
        match = re.search(selector_pattern, css_content)
        
        if match:
            # Selector exists, update property
            rules = match.group(1)
            
            # Check if property exists
            property_pattern = property_name + r'\s*:[^;]+;'
            if re.search(property_pattern, rules):
                # Property exists, replace it
                new_rules = re.sub(
                    property_pattern,
                    f"{property_name}: {property_value};",
                    rules
                )
            else:
                # Property doesn't exist, add it
                new_rules = rules.strip() + f"\n  {property_name}: {property_value};\n"
            
            # Replace the entire rule
            new_css = css_content.replace(match.group(0), f"{selector} {{\n  {new_rules.strip()}\n}}")
            return new_css
        else:
            # Selector doesn't exist, add new rule
            new_rule = f"\n{selector} {{\n  {property_name}: {property_value};\n}}\n"
            return css_content + new_rule
    
    def _get_file_path(self, folder_name: str, filename: str) -> str:
        """Get full file path for a project file"""
        return os.path.join("static", "projects", folder_name, filename)
    
    def _update_metadata_history(
        self,
        folder_name: str,
        metadata: Dict[str, Any],
        code_change: CodeChangeAction,
        updated_files: List[str]
    ):
        """Update metadata.json with change history"""
        try:
            metadata_path = os.path.join("static", "projects", folder_name, "metadata.json")
            
            # Add to change history
            if 'change_history' not in metadata:
                metadata['change_history'] = []
            
            change_record = {
                "timestamp": datetime.now().isoformat(),
                "action": code_change.action,
                "target_element": code_change.target_element,
                "change_type": "text" if code_change.change_details.old_text else "css",
                "files_modified": updated_files,
                "justification": code_change.change_details.justification
            }
            
            metadata['change_history'].append(change_record)
            
            # Save metadata
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
            
            print(f"DEBUG: Updated metadata with change history")
        except Exception as e:
            print(f"DEBUG: Error updating metadata: {e}")
    
    # ============================================
    # INTELLIGENT ASSISTANCE METHODS (Phase 5B)
    # ============================================
    
    def _find_elements_intelligently(
        self,
        html: str,
        description: str,
        context: Optional[str] = None
    ) -> List[Dict]:
        """
        Find elements using intelligent locator
        
        Args:
            html: HTML content
            description: Natural language description
            context: Additional context
        
        Returns:
            List of matching elements with confidence scores
        """
        if not INTELLIGENT_SERVICES_AVAILABLE or not self.element_finder:
            print("⚠️ Intelligent element finding not available")
            return []
        
        try:
            elements = self.element_finder.find_elements(html, description, context)
            print(f"✅ Found {len(elements)} elements for '{description}'")
            return elements
        except Exception as e:
            print(f"❌ Error finding elements: {e}")
            return []
    
    def _resolve_user_intent(self, message: str) -> Dict:
        """
        Resolve user intent from message using context
        
        Args:
            message: User message
        
        Returns:
            Intent dict with action, target, value, scope
        """
        if not INTELLIGENT_SERVICES_AVAILABLE or not self.context:
            return {
                'action': None,
                'target': None,
                'value': None,
                'scope': 'single',
                'reference_resolved': False
            }
        
        try:
            intent = self.context.infer_intent(message)
            
            if intent['reference_resolved']:
                print(f"✅ Resolved reference: {intent['target']}")
            
            return intent
        except Exception as e:
            print(f"❌ Error resolving intent: {e}")
            return {
                'action': None,
                'target': None,
                'value': None,
                'scope': 'single',
                'reference_resolved': False
            }
    
    def _add_to_context(
        self,
        role: str,
        message: str,
        metadata: Optional[Dict] = None
    ):
        """Add message to conversation context"""
        if INTELLIGENT_SERVICES_AVAILABLE and self.context:
            try:
                self.context.add_message(role, message, metadata)
            except Exception as e:
                print(f"⚠️ Error adding to context: {e}")
    
    def _record_change_in_context(
        self,
        change_type: str,
        target: str,
        old_value: Any,
        new_value: Any,
        selector: Optional[str] = None
    ):
        """Record code change in context"""
        if INTELLIGENT_SERVICES_AVAILABLE and self.context:
            try:
                self.context.add_change(
                    change_type=change_type,
                    target=target,
                    old_value=old_value,
                    new_value=new_value,
                    selector=selector
                )
                print(f"✅ Recorded change in context: {change_type} on {target}")
            except Exception as e:
                print(f"⚠️ Error recording change: {e}")
    
    def _get_conversation_context(self, messages: int = 5) -> str:
        """Get recent conversation as context string"""
        if INTELLIGENT_SERVICES_AVAILABLE and self.context:
            try:
                return self.context.get_conversation_context(messages)
            except Exception as e:
                print(f"⚠️ Error getting context: {e}")
        return ""
    
    def _enhance_prompt_with_context(self, base_prompt: str) -> str:
        """Enhance prompt with conversation context"""
        if not INTELLIGENT_SERVICES_AVAILABLE or not self.context:
            return base_prompt
        
        try:
            # Get recent conversation
            recent_context = self._get_conversation_context(3)
            
            # Get last modified element
            last_modified = self.context.get_last_modified_element()
            
            # Build enhanced prompt
            enhanced = base_prompt
            
            if recent_context:
                enhanced += f"\n\n## Recent Conversation:\n{recent_context}"
            
            if last_modified:
                enhanced += f"\n\n## Current Focus:\n"
                enhanced += f"- Element: {last_modified.get('element')}\n"
                enhanced += f"- Selector: {last_modified.get('selector')}\n"
                enhanced += f"- File: {last_modified.get('file')}\n"
            
            return enhanced
        except Exception as e:
            print(f"⚠️ Error enhancing prompt: {e}")
            return base_prompt


# Create singleton instance
assistant_manager = AssistantManager()
