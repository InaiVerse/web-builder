"""
Context Manager - Maintains conversation and project context

Tracks:
- Conversation history
- Recent changes
- Current focus (which file, which element)
- User preferences
- Project metadata

Enables:
- "Change it to blue" (knows what "it" refers to)
- "Make it bigger" (remembers last modified element)
- "Apply the same to all buttons" (understands scope)
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
from pathlib import Path
import json


class ContextManager:
    """Manages conversation and project context for intelligent assistance"""
    
    def __init__(self):
        self.conversation_history: List[Dict] = []
        self.recent_changes: List[Dict] = []
        self.current_focus: Dict = {
            'file': None,
            'element': None,
            'selector': None,
            'last_modified': None
        }
        self.user_preferences: Dict = {}
        self.project_metadata: Dict = {}
        self.reference_stack: List[Dict] = []  # Stack of "it", "that", "this" references
        
        # Maximum items to keep in history
        self.max_history = 50
        self.max_changes = 20
        self.max_references = 10
    
    def add_message(
        self,
        role: str,
        content: str,
        metadata: Optional[Dict] = None
    ):
        """Add message to conversation history"""
        
        message = {
            'role': role,
            'content': content,
            'timestamp': datetime.now().isoformat(),
            'metadata': metadata or {}
        }
        
        self.conversation_history.append(message)
        
        # Trim if too long
        if len(self.conversation_history) > self.max_history:
            self.conversation_history = self.conversation_history[-self.max_history:]
    
    def add_change(
        self,
        change_type: str,
        target: str,
        old_value: Any,
        new_value: Any,
        selector: Optional[str] = None
    ):
        """Record a code change"""
        
        change = {
            'type': change_type,
            'target': target,
            'old_value': old_value,
            'new_value': new_value,
            'selector': selector,
            'timestamp': datetime.now().isoformat()
        }
        
        self.recent_changes.append(change)
        
        # Update current focus
        self.current_focus = {
            'file': self.current_focus.get('file'),
            'element': target,
            'selector': selector,
            'last_modified': datetime.now().isoformat(),
            'change_type': change_type
        }
        
        # Add to reference stack
        self.add_reference({
            'type': 'element',
            'value': target,
            'selector': selector,
            'context': change_type
        })
        
        # Trim if too long
        if len(self.recent_changes) > self.max_changes:
            self.recent_changes = self.recent_changes[-self.max_changes:]
    
    def add_reference(self, reference: Dict):
        """Add a reference to the stack (for "it", "that", "this")"""
        
        self.reference_stack.append({
            **reference,
            'timestamp': datetime.now().isoformat()
        })
        
        # Trim if too long
        if len(self.reference_stack) > self.max_references:
            self.reference_stack = self.reference_stack[-self.max_references:]
    
    def resolve_reference(self, pronoun: str) -> Optional[Dict]:
        """
        Resolve pronouns like "it", "that", "this"
        
        Args:
            pronoun: "it", "that", "this", "them", etc.
        
        Returns:
            Reference dict or None
        """
        
        if not self.reference_stack:
            return None
        
        # Map pronouns to reference types
        pronoun_lower = pronoun.lower()
        
        if pronoun_lower in ['it', 'that', 'this']:
            # Return most recent reference
            return self.reference_stack[-1]
        
        elif pronoun_lower in ['them', 'those', 'these']:
            # Return all recent references of same type
            if self.reference_stack:
                last_type = self.reference_stack[-1]['type']
                return {
                    'type': 'multiple',
                    'items': [r for r in self.reference_stack if r['type'] == last_type]
                }
        
        return None
    
    def get_last_modified_element(self) -> Optional[Dict]:
        """Get the last modified element"""
        
        if self.current_focus.get('element'):
            return {
                'element': self.current_focus['element'],
                'selector': self.current_focus.get('selector'),
                'file': self.current_focus.get('file')
            }
        
        return None
    
    def get_recent_changes(self, count: int = 5) -> List[Dict]:
        """Get recent changes"""
        return self.recent_changes[-count:]
    
    def get_conversation_context(self, messages: int = 5) -> str:
        """Get recent conversation as context string"""
        
        recent = self.conversation_history[-messages:]
        
        context_lines = []
        for msg in recent:
            role = msg['role'].upper()
            content = msg['content'][:200]  # Truncate long messages
            context_lines.append(f"{role}: {content}")
        
        return "\n".join(context_lines)
    
    def infer_intent(self, user_message: str) -> Dict:
        """
        Infer user intent from message using context
        
        Returns:
            Dict with intent, target, action, etc.
        """
        
        message_lower = user_message.lower()
        
        intent = {
            'action': None,
            'target': None,
            'value': None,
            'scope': 'single',  # 'single', 'multiple', 'all'
            'reference_resolved': False
        }
        
        # Detect action
        action_keywords = {
            'change': ['change', 'update', 'modify', 'edit', 'set'],
            'add': ['add', 'insert', 'include', 'append'],
            'remove': ['remove', 'delete', 'hide', 'take out'],
            'style': ['color', 'size', 'font', 'background', 'border'],
            'animate': ['animate', 'animation', 'effect', 'transition']
        }
        
        for action, keywords in action_keywords.items():
            if any(keyword in message_lower for keyword in keywords):
                intent['action'] = action
                break
        
        # Detect pronouns (references)
        pronouns = ['it', 'that', 'this', 'them', 'those', 'these']
        for pronoun in pronouns:
            if f' {pronoun} ' in f' {message_lower} ' or message_lower.startswith(f'{pronoun} '):
                reference = self.resolve_reference(pronoun)
                if reference:
                    intent['target'] = reference.get('value')
                    intent['selector'] = reference.get('selector')
                    intent['reference_resolved'] = True
                    
                    if reference.get('type') == 'multiple':
                        intent['scope'] = 'multiple'
                break
        
        # Detect scope keywords
        if any(word in message_lower for word in ['all', 'every', 'each']):
            intent['scope'] = 'all'
        
        # Extract value (color, size, etc.)
        # Simple extraction - can be enhanced
        words = user_message.split()
        for i, word in enumerate(words):
            if word.lower() in ['to', 'as']:
                if i + 1 < len(words):
                    intent['value'] = words[i + 1]
                    break
        
        return intent
    
    def set_current_file(self, filename: str):
        """Set the currently active file"""
        self.current_focus['file'] = filename
    
    def set_project_metadata(self, metadata: Dict):
        """Set project metadata"""
        self.project_metadata = metadata
    
    def get_project_metadata(self) -> Dict:
        """Get project metadata"""
        return self.project_metadata
    
    def set_user_preference(self, key: str, value: Any):
        """Set user preference"""
        self.user_preferences[key] = value
    
    def get_user_preference(self, key: str, default: Any = None) -> Any:
        """Get user preference"""
        return self.user_preferences.get(key, default)
    
    def get_summary(self) -> Dict:
        """Get context summary"""
        
        return {
            'conversation_length': len(self.conversation_history),
            'recent_changes_count': len(self.recent_changes),
            'current_focus': self.current_focus,
            'reference_stack_size': len(self.reference_stack),
            'last_message': self.conversation_history[-1] if self.conversation_history else None,
            'last_change': self.recent_changes[-1] if self.recent_changes else None
        }
    
    def clear_context(self):
        """Clear all context (for new conversation)"""
        self.conversation_history = []
        self.recent_changes = []
        self.current_focus = {
            'file': None,
            'element': None,
            'selector': None,
            'last_modified': None
        }
        self.reference_stack = []
    
    def save_context(self, filepath: str):
        """Save context to file"""
        
        context_data = {
            'conversation_history': self.conversation_history,
            'recent_changes': self.recent_changes,
            'current_focus': self.current_focus,
            'user_preferences': self.user_preferences,
            'project_metadata': self.project_metadata,
            'reference_stack': self.reference_stack,
            'saved_at': datetime.now().isoformat()
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(context_data, f, indent=2, ensure_ascii=False)
    
    def load_context(self, filepath: str):
        """Load context from file"""
        
        with open(filepath, 'r', encoding='utf-8') as f:
            context_data = json.load(f)
        
        self.conversation_history = context_data.get('conversation_history', [])
        self.recent_changes = context_data.get('recent_changes', [])
        self.current_focus = context_data.get('current_focus', {})
        self.user_preferences = context_data.get('user_preferences', {})
        self.project_metadata = context_data.get('project_metadata', {})
        self.reference_stack = context_data.get('reference_stack', [])


# Singleton instance
context_manager = ContextManager()
