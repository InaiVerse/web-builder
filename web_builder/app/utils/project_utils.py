"""
Project utility functions for handling project folder formats
"""

import os
import re
from pathlib import Path
from typing import Optional, Tuple

def parse_project_folder_name(folder_name: str) -> Optional[Tuple[int, int, str]]:
    """
    Parse project folder name and extract user_id, project_id, and project_name.
    
    Supports both formats:
    - New format: userid_projectid_projectname
    - Old format: useridprojectidprojectname (without underscores)
    
    Returns:
        Tuple of (user_id, project_id, project_name) if parsing succeeds, None otherwise
    """
    # Try new format first: userid_projectid_projectname
    new_pattern = r'^(\d+)_(\d+)_(.+)$'
    match = re.match(new_pattern, folder_name)
    if match:
        user_id = int(match.group(1))
        project_id = int(match.group(2))
        project_name = match.group(3).replace('-', ' ')  # Convert back to spaces
        return user_id, project_id, project_name
    
    # Try old format: useridprojectidprojectname
    old_pattern = r'^(\d+)(\d+)([a-zA-Z0-9\-]+)$'
    match = re.match(old_pattern, folder_name)
    if match:
        user_id = int(match.group(1))
        project_id = int(match.group(2))
        project_name = match.group(3).replace('-', ' ')  # Convert back to spaces
        return user_id, project_id, project_name
    
    return None

def generate_project_folder_name(user_id: int, project_id: int, project_name: str) -> str:
    """
    Generate project folder name in the format: userid_projectid_projectname
    
    Args:
        user_id: User ID
        project_id: Project ID  
        project_name: Project name (will be converted to lowercase with dashes)
    
    Returns:
        Folder name string
    """
    # Convert project name to lowercase and replace spaces with dashes
    clean_name = project_name.replace(' ', '-').lower()
    return f"{user_id}_{project_id}_{clean_name}"

def find_project_folder(user_id: int, project_id: int, project_name: str, projects_path: str = "static/projects") -> Optional[str]:
    """
    Find project folder supporting both old and new formats.
    
    Args:
        user_id: User ID
        project_id: Project ID
        project_name: Project name
        projects_path: Base path to projects directory
    
    Returns:
        Full path to project folder if found, None otherwise
    """
    projects_dir = Path(projects_path)
    if not projects_dir.exists():
        return None
    
    # Try new format first
    new_folder_name = generate_project_folder_name(user_id, project_id, project_name)
    new_folder_path = projects_dir / new_folder_name
    if new_folder_path.exists():
        return str(new_folder_path)
    
    # Try old format (for backward compatibility)
    old_folder_name = f"{user_id}{project_id}{project_name.replace(' ', '-').lower()}"
    old_folder_path = projects_dir / old_folder_name
    if old_folder_path.exists():
        return str(old_folder_path)
    
    return None
