import os
import json
from datetime import datetime
from typing import Dict, Any

class FileService:
    def __init__(self):
        self.data_folder = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
        self.ensure_data_folder_exists()
    
    def ensure_data_folder_exists(self):
        """Create data folder if it doesn't exist"""
        if not os.path.exists(self.data_folder):
            os.makedirs(self.data_folder)
            print(f"Created data folder: {self.data_folder}")
    
    def save_blueprint_to_file(self, title: str, content: str, prompt: str = None, 
                               tone: str = "professional", detail_level: str = "comprehensive",
                               tokens_used: int = 0, model_used: str = "llama-3.1-8b-instant") -> Dict[str, Any]:
        """Save blueprint to a file in the data folder"""
        try:
            # Generate filename from title and timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).rstrip()
            safe_title = safe_title.replace(' ', '_')
            filename = f"{safe_title}_{timestamp}.md"
            filepath = os.path.join(self.data_folder, filename)
            
            # Create blueprint metadata
            metadata = {
                "title": title,
                "prompt": prompt,
                "tone": tone,
                "detail_level": detail_level,
                "tokens_used": tokens_used,
                "model_used": model_used,
                "created_at": datetime.now().isoformat(),
                "filename": filename
            }
            
            # Save blueprint with metadata
            blueprint_content = f"""---
{json.dumps(metadata, indent=2)}
---
 
# {title}

{content}
"""
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(blueprint_content)
            
            print(f"Blueprint saved to: {filepath}")
            
            return {
                "success": True,
                "filename": filename,
                "filepath": filepath,
                "metadata": metadata
            }
            
        except Exception as e:
            print(f"Error saving blueprint to file: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    # def get_saved_blueprints(self) -> list:
    #     """Get list of all saved blueprints"""
    #     try:
    #         blueprints = []
            
    #         if os.path.exists(self.data_folder):
    #             for filename in os.listdir(self.data_folder):
    #                 if filename.endswith('.md'):
    #                     filepath = os.path.join(self.data_folder, filename)
                        
    #                     try:
    #                         # Read file and extract metadata
    #                         with open(filepath, 'r', encoding='utf-8') as f:
    #                             content = f.read()
                            
    #                         # Parse YAML front matter
    #                         if content.startswith('---\n'):
    #                             try:
    #                                 end_of_metadata = content.find('\n---\n', 4)
    #                                 if end_of_metadata != -1:
    #                                     metadata_str = content[4:end_of_metadata]
    #                                     metadata = json.loads(metadata_str)
    #                                     metadata['filepath'] = filepath
    #                                     metadata['filename'] = filename
    #                                     blueprints.append(metadata)
    #                             except json.JSONDecodeError:
    #                                 # If metadata parsing fails, create basic metadata
    #                                 blueprints.append({
    #                                     'title': filename.replace('.md', ''),
    #                                     'filename': filename,
    #                                     'filepath': filepath,
    #                                     'created_at': datetime.fromtimestamp(os.path.getctime(filepath)).isoformat()
    #                                 })
    #                     except Exception as e:
    #                         print(f"Error reading blueprint {filename}: {str(e)}")
    #                         continue
            
    #         # Sort by creation date (newest first)
    #         blueprints.sort(key=lambda x: x.get('created_at', ''), reverse=True)
            
    #         return blueprints
            
    #     except Exception as e:
    #         print(f"Error getting saved blueprints: {str(e)}")
    #         return []
    
    # def get_blueprint_content(self, filename: str) -> Dict[str, Any]:
    #     """Get content of a specific blueprint"""
    #     try:
    #         filepath = os.path.join(self.data_folder, filename)
            
    #         if not os.path.exists(filepath):
    #             return {"success": False, "error": "Blueprint not found"}
            
    #         with open(filepath, 'r', encoding='utf-8') as f:
    #             content = f.read()
            
    #         # Parse YAML front matter
    #         if content.startswith('---\n'):
    #             try:
    #                 end_of_metadata = content.find('\n---\n', 4)
    #                 if end_of_metadata != -1:
    #                     metadata_str = content[4:end_of_metadata]
    #                     metadata = json.loads(metadata_str)
    #                     blueprint_content = content[end_of_metadata + 5:]  # Skip the closing ---
                        
    #                     return {
    #                         "success": True,
    #                         "metadata": metadata,
    #                         "content": blueprint_content.strip()
    #                     }
    #             except json.JSONDecodeError:
    #                 pass
            
    #         # If no metadata, return basic content
    #         return {
    #             "success": True,
    #             "metadata": {"title": filename.replace('.md', '')},
    #             "content": content
    #         }
            
    #     except Exception as e:
    #         print(f"Error reading blueprint {filename}: {str(e)}")
    #         return {"success": False, "error": str(e)}
    
    # def delete_blueprint(self, filename: str) -> Dict[str, Any]:
    #     """Delete a blueprint file"""
    #     try:
    #         filepath = os.path.join(self.data_folder, filename)
            
    #         if not os.path.exists(filepath):
    #             return {"success": False, "error": "Blueprint not found"}
            
    #         os.remove(filepath)
    #         print(f"Deleted blueprint: {filepath}")
            
    #         return {"success": True, "message": "Blueprint deleted successfully"}
            
    #     except Exception as e:
    #         print(f"Error deleting blueprint {filename}: {str(e)}")
    #         return {"success": False, "error": str(e)}

# Global file service instance
file_service = FileService()
