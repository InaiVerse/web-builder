"""
Real-time project collaboration using Socket.IO
Handles file changes, cursor positions, and user presence for project members
"""

import json
from typing import Dict, Set, Any
from fastapi import HTTPException
from sqlalchemy.orm import Session
from web_builder.app.models.project import Project, ProjectMember
from web_builder.app.db.session import get_db


class ProjectCollaborationManager:
    def __init__(self):
        # project_id -> set of socket_ids
        self.project_rooms: Dict[int, Set[str]] = {}
        # socket_id -> user_id
        self.socket_users: Dict[str, int] = {}
        # socket_id -> project_id
        self.socket_projects: Dict[str, int] = {}

    async def join_project_room(self, sio, socket_id: str, user_id: int, project_id: int, db: Session):
        """Join user to project collaboration room"""
        # Check if user is project owner or member
        is_owner = db.query(Project).filter(
            Project.id == project_id,
            Project.user_id == user_id
        ).first() is not None
        
        is_member = db.query(ProjectMember).filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == user_id
        ).first() is not None
        
        if not (is_owner or is_member):
            await sio.emit("error", {"message": "Not a member of this project"}, room=socket_id)
            return False
            
        # Leave previous room if any
        await self.leave_project_room(sio, socket_id)
        
        # Join new room
        room_name = f"project_{project_id}"
        await sio.enter_room(socket_id, room_name)
        
        # Track mappings
        if project_id not in self.project_rooms:
            self.project_rooms[project_id] = set()
        self.project_rooms[project_id].add(socket_id)
        self.socket_users[socket_id] = user_id
        self.socket_projects[socket_id] = project_id
        
        # Notify other members
        await sio.emit("user_joined", {
            "user_id": user_id,
            "message": f"User {user_id} joined the project"
        }, room=room_name, skip_sid=socket_id)
        
        # Send current active users list to new user
        active_users = []
        for sid in self.project_rooms.get(project_id, set()):
            if sid != socket_id and sid in self.socket_users:
                active_users.append(self.socket_users[sid])
        
        await sio.emit("active_users", {
            "users": active_users,
            "count": len(active_users)
        }, room=socket_id)
        
        return True

    async def leave_project_room(self, sio, socket_id: str):
        """Leave project collaboration room"""
        if socket_id not in self.socket_projects:
            return
            
        project_id = self.socket_projects[socket_id]
        user_id = self.socket_users.get(socket_id)
        room_name = f"project_{project_id}"
        
        # Leave room
        await sio.leave_room(socket_id, room_name)
        
        # Remove from tracking
        if project_id in self.project_rooms:
            self.project_rooms[project_id].discard(socket_id)
            if not self.project_rooms[project_id]:
                del self.project_rooms[project_id]
        
        self.socket_users.pop(socket_id, None)
        self.socket_projects.pop(socket_id, None)
        
        # Notify remaining users
        await sio.emit("user_left", {
            "user_id": user_id,
            "message": f"User {user_id} left the project"
        }, room=room_name)

    async def broadcast_file_change(self, sio, socket_id: str, file_path: str, content: str, operation: str = "update"):
        """Broadcast file changes to all project members"""
        if socket_id not in self.socket_projects:
            return
            
        project_id = self.socket_projects[socket_id]
        user_id = self.socket_users[socket_id]
        room_name = f"project_{project_id}"
        
        await sio.emit("file_changed", {
            "file_path": file_path,
            "content": content,
            "operation": operation,
            "changed_by": user_id,
            "timestamp": self._get_timestamp()
        }, room=room_name, skip_sid=socket_id)

    async def broadcast_cursor_position(self, sio, socket_id: str, file_path: str, line: int, column: int):
        """Broadcast cursor position to all project members"""
        if socket_id not in self.socket_projects:
            return
            
        project_id = self.socket_projects[socket_id]
        user_id = self.socket_users[socket_id]
        room_name = f"project_{project_id}"
        
        await sio.emit("cursor_position", {
            "file_path": file_path,
            "line": line,
            "column": column,
            "user_id": user_id
        }, room=room_name, skip_sid=socket_id)

    async def broadcast_selection(self, sio, socket_id: str, file_path: str, start: dict, end: dict):
        """Broadcast text selection to all project members"""
        if socket_id not in self.socket_projects:
            return
            
        project_id = self.socket_projects[socket_id]
        user_id = self.socket_users[socket_id]
        room_name = f"project_{project_id}"
        
        await sio.emit("text_selection", {
            "file_path": file_path,
            "start": start,
            "end": end,
            "user_id": user_id
        }, room=room_name, skip_sid=socket_id)

    async def broadcast_user_typing(self, sio, socket_id: str, file_path: str, is_typing: bool):
        """Broadcast typing status to all project members"""
        if socket_id not in self.socket_projects:
            return
            
        project_id = self.socket_projects[socket_id]
        user_id = self.socket_users[socket_id]
        room_name = f"project_{project_id}"
        
        await sio.emit("user_typing", {
            "file_path": file_path,
            "is_typing": is_typing,
            "user_id": user_id
        }, room=room_name, skip_sid=socket_id)

    def get_project_members(self, project_id: int, db: Session) -> list:
        """Get all members of a project"""
        members = db.query(ProjectMember).filter(
            ProjectMember.project_id == project_id
        ).all()
        return [{"user_id": m.user_id, "role": m.role} for m in members]

    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        import time
        return str(int(time.time() * 1000))


# Global instance
collaboration_manager = ProjectCollaborationManager()


# Socket.IO event handlers
async def handle_join_project(sio, sid, data, db):
    """Handle join project event"""
    try:
        user_id = data.get("user_id")
        project_id = data.get("project_id")
        
        if not user_id or not project_id:
            await sio.emit("error", {"message": "Missing user_id or project_id"}, room=sid)
            return
            
        success = await collaboration_manager.join_project_room(sio, sid, user_id, project_id, db)
        if success:
            await sio.emit("joined_project", {"project_id": project_id}, room=sid)
        else:
            await sio.emit("error", {"message": "Failed to join project"}, room=sid)
            
    except Exception as e:
        await sio.emit("error", {"message": str(e)}, room=sid)


async def handle_file_change(sio, sid, data):
    """Handle file change event"""
    try:
        file_path = data.get("file_path")
        content = data.get("content")
        operation = data.get("operation", "update")
        
        if not file_path or content is None:
            await sio.emit("error", {"message": "Missing file_path or content"}, room=sid)
            return
            
        await collaboration_manager.broadcast_file_change(sio, sid, file_path, content, operation)
        
    except Exception as e:
        await sio.emit("error", {"message": str(e)}, room=sid)


async def handle_cursor_position(sio, sid, data):
    """Handle cursor position event"""
    try:
        file_path = data.get("file_path")
        line = data.get("line")
        column = data.get("column")
        
        if not all([file_path, line is not None, column is not None]):
            await sio.emit("error", {"message": "Missing cursor data"}, room=sid)
            return
            
        await collaboration_manager.broadcast_cursor_position(sio, sid, file_path, line, column)
        
    except Exception as e:
        await sio.emit("error", {"message": str(e)}, room=sid)


async def handle_user_typing(sio, sid, data):
    """Handle user typing event"""
    try:
        file_path = data.get("file_path")
        is_typing = data.get("is_typing", False)
        
        if not file_path:
            await sio.emit("error", {"message": "Missing file_path"}, room=sid)
            return
            
        await collaboration_manager.broadcast_user_typing(sio, sid, file_path, is_typing)
        
    except Exception as e:
        await sio.emit("error", {"message": str(e)}, room=sid)


async def handle_disconnect(sio, sid):
    """Handle client disconnect"""
    await collaboration_manager.leave_project_room(sio, sid)