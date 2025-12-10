import os
import time
from pathlib import Path
from contextlib import asynccontextmanager

import socketio
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from starlette.middleware.base import BaseHTTPMiddleware


# -------------------------------------------
# Website Builder Imports
# -------------------------------------------
from web_builder.app.core.error_handlers import register_exception_handlers
from web_builder.app.db.session import engine
from web_builder.app.db.base import Base
from web_builder.app.api.v1 import auth, other, social_login, team, invite
from web_builder.app.api.v1.project import router as project_router
from web_builder.app.utils.project_collobration import (
    handle_join_project, handle_file_change, handle_cursor_position,
    handle_user_typing, handle_disconnect, collaboration_manager
)

# -------------------------------------------
# Blueprint Generator Imports
# -------------------------------------------
from blueprint.app.api import ai, prompt_enhancer
from blueprint.app.core.config import settings as blueprint_settings

# -------------------------------------------
# AI Project Imports
# -------------------------------------------
from ai_project.app.api.v1.chat import router as chat_router
from ai_project.app.core.config import settings as ai_settings

# ============================================================
# Old AI Website Generation Routes (RESTORED)
# ============================================================
from AI.api.ai_routes import router as ai_website_router

# ===========================================
# PATHS
# ===========================================
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

FRONTEND_BLUEPRINT_PATH = os.path.join(BASE_DIR, "frontend-blueprint")
FRONTEND_REACT_PATH = os.path.join(BASE_DIR, "frontend")
FRONTEND_PATH = (
    FRONTEND_BLUEPRINT_PATH if os.path.exists(FRONTEND_BLUEPRINT_PATH) else FRONTEND_REACT_PATH
)

STORAGE_UPLOADS_PATH = os.path.join(BASE_DIR, "storage", "uploads")
ai_settings.projects_dir.mkdir(exist_ok=True)
os.makedirs(STORAGE_UPLOADS_PATH, exist_ok=True)


# ===========================================
# SOCKET.IO
# ===========================================
sio = socketio.AsyncServer(
    cors_allowed_origins=blueprint_settings.cors_origins_list,
    async_mode="asgi"
)

ai.set_socketio_instance(sio)


class SocketIOManager:
    def __init__(self):
        self.connected_clients = set()


socket_manager = SocketIOManager()


@sio.event
async def connect(sid, environ):
    print(f"Client connected: {sid}")
    socket_manager.connected_clients.add(sid)
    await sio.emit("connection_status", {"connected": True}, room=sid)


@sio.event
async def ping(sid, data=None):
    await sio.emit("pong", {"timestamp": time.time()}, room=sid)


@sio.event
async def generation_status(sid, data):
    await sio.emit("generation_update", data)


# ===========================================
# PROJECT COLLABORATION EVENTS
# ===========================================
@sio.event
async def join_project(sid, data):
    """Handle join project event"""
    from web_builder.app.db.session import SessionLocal
    db = SessionLocal()
    try:
        await handle_join_project(sio, sid, data, db)
    finally:
        db.close()


@sio.event
async def leave_project(sid, data):
    """Handle leave project event"""
    await collaboration_manager.leave_project_room(sio, sid)
    await sio.emit("left_project", {"message": "Left project"}, room=sid)


@sio.event
async def file_change(sid, data):
    """Handle file change event"""
    await handle_file_change(sio, sid, data)


@sio.event
async def cursor_position(sid, data):
    """Handle cursor position event"""
    await handle_cursor_position(sio, sid, data)


@sio.event
async def user_typing(sid, data):
    """Handle user typing event"""
    await handle_user_typing(sio, sid, data)


@sio.event
async def text_selection(sid, data):
    """Handle text selection event"""
    try:
        file_path = data.get("file_path")
        start = data.get("start")
        end = data.get("end")
        
        if not all([file_path, start, end]):
            await sio.emit("error", {"message": "Missing selection data"}, room=sid)
            return
            
        await collaboration_manager.broadcast_selection(sio, sid, file_path, start, end)
        
    except Exception as e:
        await sio.emit("error", {"message": str(e)}, room=sid)


@sio.event
async def disconnect(sid):
    print(f"Client disconnected: {sid}")
    socket_manager.connected_clients.discard(sid)
    # Handle project collaboration cleanup
    await collaboration_manager.leave_project_room(sio, sid)
    await sio.emit("user_disconnected", {"sid": sid})


# ===========================================
# LIFESPAN EVENTS
# ===========================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Starting Unified Backend...")
    print("Blueprint Storage:", STORAGE_UPLOADS_PATH)
    print("User Projects:", ai_settings.projects_dir)
    yield
    print("Shutting down Unified Backend...")


# ===========================================
# FASTAPI APP
# ===========================================
app = FastAPI(
    title="Unified AI + Website Builder Platform",
    description="Merged API combining Website Builder, Blueprint Generator, and AI Chat System",
    version="2.0.0",
    lifespan=lifespan,
)

# -------------------------------------------
# CORS FOR ALL MODULES
# -------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "*",
        "http://localhost:5173",
        "http://192.168.1.88:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ===========================================
# NO-CACHE MIDDLEWARE  (FROM OLD MAIN.PY)
# ===========================================
class NoCacheMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        response = await call_next(request)
        if "/projects/" in request.url.path:
            response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate, max-age=0"
            response.headers["Pragma"] = "no-cache"
            response.headers["Expires"] = "0"
        return response

app.add_middleware(NoCacheMiddleware)


# ===========================================
# WEBSITE BUILDER ROUTES
# ===========================================
AUTH_PREFIX = "/auth"
app.include_router(auth.router, prefix=AUTH_PREFIX, tags=["Auth"])
app.include_router(other.router, prefix=AUTH_PREFIX, tags=["Other"])
app.include_router(project_router, prefix=AUTH_PREFIX, tags=["Projects"])
app.include_router(social_login.router, prefix=AUTH_PREFIX, tags=["Social Login"])
app.include_router(team.router, prefix=AUTH_PREFIX, tags=["Teams"])
app.include_router(invite.router, prefix=AUTH_PREFIX, tags=["Invites"])

# Create DB tables
Base.metadata.create_all(bind=engine)

# Register global exception handlers
register_exception_handlers(app)


# ============================================================
# BLUEPRINT GENERATOR ROUTES
# ============================================================
app.include_router(ai.router, tags=["Blueprint AI"])
app.include_router(prompt_enhancer.router, tags=["Prompt Enhancer"])


# ============================================================
# AI PROJECT CHAT ROUTES
# ============================================================
app.include_router(chat_router, tags=["AI Chat"])

# ============================================================
# OLD AI WEBSITE BUILDER ROUTES (RESTORED)
# ============================================================
app.include_router(ai_website_router, tags=["AI Website Builder"])


# ============================================================
# CUSTOM VALIDATION ERROR (OPTIONAL RESTORE)
# ============================================================
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    print(f"DEBUG Validation Error: {exc.errors()}")
    body = await request.body()
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": exc.errors(),
            "request_body": body.decode() if body else None
        }
    )


# ===========================================
# /health & /api ENDPOINTS
# ===========================================
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "groq_api": "configured" if blueprint_settings.groq_api_key else "missing",
        "project_dir": str(ai_settings.projects_dir)
    }


@app.get("/info")
def info():
    return {
        "message": "Unified Backend Running",
        "modules": [
            "Website Builder", "Blueprint Generator", "AI Chat",
            "AI Website Generator", "Teams", "Projects", "Auth"
        ]
    }


# ===========================================
# STATIC FRONTEND SERVING
# ===========================================
if os.path.exists(FRONTEND_PATH):
    app.mount("/static", StaticFiles(directory=FRONTEND_PATH), name="static")

    @app.get("/")
    async def serve_index():
        return FileResponse(os.path.join(FRONTEND_PATH, "index.html"))

    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        file_path = os.path.join(FRONTEND_PATH, full_path)
        if os.path.exists(file_path) and os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(FRONTEND_PATH, "index.html"))


# ===========================================
# SOCKET.IO WRAPPER
# ===========================================
app = socketio.ASGIApp(sio, app)


# ===========================================
# SERVER RUNNER
# ===========================================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=2020,  # Unified API port
        reload=True,
        log_level="debug"
    )
