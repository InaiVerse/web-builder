"""
File operations utility for saving generated projects to disk
"""
from pathlib import Path
import os


def save_project_to_disk(structure, base_path: Path):
    """
    Recursively save project structure to disk
    
    Args:
        structure: Project structure dict with 'type', 'name', 'content', 'children'
        base_path: Base directory path where project should be saved
    """
    if structure.get("type") == "file":
        file_path = base_path / structure["name"]
        # Ensure parent directory exists
        if not file_path.parent.exists():
            file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(structure.get("content", ""), encoding="utf-8")
    elif structure.get("type") == "directory":
        dir_path = base_path / structure["name"]
        dir_path.mkdir(parents=True, exist_ok=True)
        for child in structure.get("children", []):
            save_project_to_disk(child, dir_path)


def read_project_from_disk(base_path: Path):
    """
    Recursively read project structure from disk
    """
    if not base_path.exists():
        return None
        
    name = base_path.name
    
    if base_path.is_file():
        try:
            content = base_path.read_text(encoding="utf-8", errors="ignore")
            return {
                "name": name,
                "type": "file",
                "content": content
            }
        except Exception:
            return None
            
    elif base_path.is_dir():
        children = []
        try:
            for item in base_path.iterdir():
                # Skip hidden files/dirs and __pycache__ and venv
                if item.name.startswith(".") or item.name == "__pycache__" or item.name == "venv" or item.name == "node_modules":
                    continue
                child = read_project_from_disk(item)
                if child:
                    children.append(child)
            return {
                "name": name,
                "type": "directory",
                "children": children
            }
        except Exception:
            return None
