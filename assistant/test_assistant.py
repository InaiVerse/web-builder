"""
Interactive WebDev Guide Assistant - Test with user input

Features:
- Type your own questions
- Automatic mode detection (Advisory vs Implementation)
- Concise responses
- Multi-language support (English, Hindi, Gujarati)
"""
import requests
import json
from typing import List, Dict

BASE_URL = "http://localhost:4000"

class InteractiveAssistant:
    def __init__(self):
        self.conversation_history: List[Dict] = []
        self.current_code = ""
        
    def detect_language(self, text: str) -> str:
        """Detect the language of user input"""
        # Simple language detection based on character ranges
        if any('\u0900' <= char <= '\u097F' for char in text):  # Devanagari (Hindi)
            return "hindi"
        elif any('\u0A80' <= char <= '\u0AFF' for char in text):  # Gujarati
            return "gujarati"
        else:
            return "english"
    
    def chat(self, message: str) -> Dict:
        """Send a message to the assistant"""
        # Detect language
        language = self.detect_language(message)
        
        # Add language instruction to the message
        if language == "hindi":
            enhanced_message = f"{message}\n\n(कृपया हिंदी में संक्षिप्त उत्तर दें - Please respond concisely in Hindi)"
        elif language == "gujarati":
            enhanced_message = f"{message}\n\n(કૃપા કરીને ગુજરાતીમાં સંક્ષિપ્ત જવાબ આપો - Please respond concisely in Gujarati)"
        else:
            enhanced_message = f"{message}\n\n(Please respond concisely in 2-3 sentences)"
        
        payload = {
            "message": enhanced_message,
            "conversation_history": self.conversation_history,
            "current_code": self.current_code if self.current_code else None
        }
        
        try:
            response = requests.post(f"{BASE_URL}/assistant/chat", json=payload)
            data = response.json()
            
            # Update conversation history
            self.conversation_history.append({
                "role": "user",
                "content": message
            })
            self.conversation_history.append({
                "role": "assistant",
                "content": data.get('response', '')
            })
            
            return data
            
        except requests.exceptions.ConnectionError:
            return {
                "success": False,
                "error": "Could not connect to server. Make sure it's running on http://localhost:4000"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def display_response(self, data: Dict):
        """Display the assistant's response"""
        if not data.get('success', False):
            print(f"\n❌ Error: {data.get('error', 'Unknown error')}")
            return
        
        mode = data.get('mode', 'unknown')
        response = data.get('response', '')
        code_change = data.get('code_change')
        
        # Display mode indicator
        if mode == "advisory":
            print("\n💡 Advisory Mode (Suggestion)")
        else:
            print("\n🔧 Implementation Mode (Applying Change)")
        
        print("─" * 60)
        print(response)
        
        # Display code change if present
        if code_change:
            print("\n📝 Code Change:")
            print(f"   Target: {code_change['target_element']}")
            if code_change['change_details'].get('css_property'):
                print(f"   Property: {code_change['change_details']['css_property']}")
            print(f"   New Value: {code_change['change_details']['new_value']}")
            print(f"   Reason: {code_change['change_details']['justification']}")
        
        print("─" * 60)
    
    def set_code_context(self, code: str):
        """Set the current code context"""
        self.current_code = code
        print(f"\n✅ Code context set ({len(code)} characters)")
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        self.current_code = ""
        print("\n✅ Conversation history cleared")
    
    def show_help(self):
        """Show help message"""
        print("\n" + "=" * 60)
        print("🤖 WebDev Guide Assistant - Interactive Mode")
        print("=" * 60)
        print("\nCommands:")
        print("  /help     - Show this help message")
        print("  /code     - Set code context for next question")
        print("  /clear    - Clear conversation history")
        print("  /quit     - Exit the assistant")
        print("\nLanguage Support:")
        print("  - English: Type in English")
        print("  - हिंदी: हिंदी में टाइप करें")
        print("  - ગુજરાતી: ગુજરાતીમાં ટાઇપ કરો")
        print("\nMode Detection:")
        print("  - Advisory: Ask questions (What color?, Should I?, etc.)")
        print("  - Implementation: Use action words (Apply, Change, Set, etc.)")
        print("\nExamples:")
        print("  Advisory: 'What color should I use for my button?'")
        print("  Advisory (Hindi): 'मेरे बटन के लिए कौन सा रंग अच्छा है?'")
        print("  Implementation: 'Change it to red'")
        print("  Implementation (Hindi): 'इसे लाल रंग में बदलें'")
        print("=" * 60)


def main():
    assistant = InteractiveAssistant()
    assistant.show_help()
    
    print("\n✨ Ready! Type your question or command...\n")
    
    while True:
        try:
            # Get user input
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            # Handle commands
            if user_input.lower() == '/quit':
                print("\n👋 Goodbye!")
                break
            
            elif user_input.lower() == '/help':
                assistant.show_help()
                continue
            
            elif user_input.lower() == '/clear':
                assistant.clear_history()
                continue
            
            elif user_input.lower() == '/code':
                print("\nEnter your code (press Enter twice when done):")
                code_lines = []
                while True:
                    line = input()
                    if line == "":
                        if code_lines and code_lines[-1] == "":
                            break
                    code_lines.append(line)
                
                code = "\n".join(code_lines[:-1])  # Remove last empty line
                assistant.set_code_context(code)
                continue
            
            # Send message to assistant
            print("\n⏳ Thinking...")
            data = assistant.chat(user_input)
            assistant.display_response(data)
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()
