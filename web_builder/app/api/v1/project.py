from fastapi import APIRouter, Depends, UploadFile, File, Form,HTTPException
from sqlalchemy.orm import Session
import os, base64

from web_builder.app.utils.project_utils import generate_project_folder_name
from web_builder.app.db.session import get_db
from web_builder.app.models.project import Project, ProjectMember
from web_builder.app.core.dependencies import get_current_user
from web_builder.app.schemas.project import ProjectCreate, ProjectFetchRequest,DeleteProjectRequest, ProjectJoin,ProjectExit


router = APIRouter(prefix="/project", tags=["Projects"])


# --------------------------------------------------
# CREATE PROJECT (DB + FOLDER)
# --------------------------------------------------
@router.post("/create")
def create_project(
    data: ProjectCreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user_id = current_user["user_id"]
    project_name = data.project_name
    project_type = data.project_type
    code = getattr(data, "code", None)

    # validate project_type
    allowed_types = {"web", "project", "ide"}
    if project_type.lower() not in allowed_types:
        raise HTTPException(400, "Invalid project_type")

    # Validate code condition
    if project_type.lower() == "project" and not code:
        raise HTTPException(400, "Code required for project type")
    if project_type.lower() in {"web", "ide"} and code:
        raise HTTPException(400, "Code not allowed for web/ide")

    # Create project
    new_project = Project(
        user_id=user_id,
        project_name=project_name,
        project_type=project_type,
        folder_path="",
        role="admin",
        code=code
    )
    
    db.add(new_project)
    db.flush()

    # Create folder
    folder_name = generate_project_folder_name(user_id, new_project.id, project_name)
    full_path = os.path.join("static/projects", folder_name)
    os.makedirs(full_path, exist_ok=True)

    new_project.folder_path = full_path
    db.commit()
    db.refresh(new_project)

    return {
        "status": True,
        "message": "Project created successfully",
        "data": {
            "project_id": new_project.id,
            "project_name": project_name,
            "project_type": project_type,
            "code": code,
            "role": "admin"
        }
    }

@router.post("/join-project")
def join_project(
    data: ProjectJoin,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user_id = current_user["user_id"]

    # Find project
    project = db.query(Project).filter(
        Project.project_name == data.project_name,
        Project.code == data.code
    ).first()

    if not project:
        raise HTTPException(404, "Invalid project name or code")

    # Check if already joined
    existing = db.query(ProjectMember).filter(
        ProjectMember.project_id == project.id,
        ProjectMember.user_id == user_id
    ).first()

    if existing:
        # If already member, just return success with their role
        return {
            "status": True,
            "message": "Already connected to project",
            "data": {
                "project_id": project.id,
                "project_name": project.project_name,
                "role": existing.role
            }
        }
          # Check member limit (max 5 members per project)
    member_count = db.query(ProjectMember).filter(
        ProjectMember.project_id == project.id
    ).count()
    
    if member_count >= 5:
        raise HTTPException(400, "Project has reached maximum member limit of 5")

    # Determine role
    if project.user_id == user_id:
        role = "admin"
    else:
        role = "member"

    # Add new member
    new_member = ProjectMember(
        project_id=project.id,
        user_id=user_id,
        project_name=project.project_name, 
        role=role
    )

    db.add(new_member)
    db.commit()
    db.refresh(new_member)

    return {
        "status": True,
        "message": f"Joined project '{project.project_name}' successfully",
        "data": {
            "project_id": project.id,
            "project_name": project.project_name,
            "role": role
        }
    }

@router.post("/exit-project")
def exit_project(
    data: ProjectExit,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user_id = current_user["user_id"]
    project_name = data.project_name

    # 1️⃣ Find the project by name
    project = db.query(Project).filter(
        Project.project_name == project_name
    ).first()

    if not project:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    # 2️⃣ Delete member entry
    member = db.query(ProjectMember).filter(
        ProjectMember.project_id == project.id,
        ProjectMember.user_id == user_id
    ).first()

    if not member:
        raise HTTPException(
            status_code=400,
            detail="You are not a member of this project"
        )

    db.delete(member)
    db.commit()

    return {
        "status": True,
        "message": f"You have successfully exited '{project_name}'"
    }

# --------------------------------------------------
# GET PROJECT LIST
# --------------------------------------------------
@router.get("/list")
def get_projects(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user_id = current_user["user_id"]

    projects = db.query(Project).filter(Project.user_id == user_id).all()

    result = []
    for p in projects:
        folder_name = os.path.basename(p.folder_path) if p.folder_path else ""
        result.append({
            "project_id": p.id,
            "project_name": p.project_name,
            "folder_name": folder_name,
            "project_type": p.project_type,
            "created_at": p.created_at.isoformat() if p.created_at else None
        })

    return {
        "status": True,
        "message": "Projects fetched successfully",
        "data": result
    }


# --------------------------------------------------
# FETCH FULL PROJECT FOLDER 
# --------------------------------------------------
@router.post("/fetch-folder")
async def fetch_project_folder(
    req: ProjectFetchRequest,   # { "project_name": "" }
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    import os, base64, json

    user_id = current_user["user_id"]

    # Check if user is owner OR member
    project = db.query(Project).filter(
        Project.project_name == req.project_name,
        Project.id == req.project_id,
        Project.user_id == user_id
    ).first()

    # If not owner, check if member
    if not project:
        member = db.query(ProjectMember).filter(
            ProjectMember.project_id == req.project_id,
            ProjectMember.user_id == user_id
        ).first()
        
        if member:
            project = db.query(Project).filter(
                Project.project_name == req.project_name,
                Project.id == req.project_id
            ).first()

    if not project:
        return {"status": False, "message": "Project not found or access denied!"}

    folder_path = project.folder_path
    if not os.path.exists(folder_path):
        return {"status": False, "message": "Folder missing on server!"}

    files_data = {}

    # ----------------------------------------------------------
    # 📁 BUILD FOLDER TREE (VS Code style structure)
    # ----------------------------------------------------------
    def build_tree(path):
        tree = []
        items = sorted(os.listdir(path))

        for item in items:
            full_path = os.path.join(path, item)

            if os.path.isdir(full_path):
                tree.append({
                    "name": item,
                    "type": "folder",
                    "children": build_tree(full_path)
                })
            else:
                tree.append({
                    "name": item,
                    "type": "file"
                })

        return tree

    folder_tree = build_tree(folder_path)

    # ----------------------------------------------------------
    # 📄 READ ALL FILES (Universal Text + Binary)
    # ----------------------------------------------------------
    for root, _, files in os.walk(folder_path):
        for file in files:
            full_path = os.path.join(root, file)

            # Relative path (important for frontend)
            rel_path = os.path.relpath(full_path, folder_path)

            # FIX Windows backslashes → forward slashes
            rel_path = rel_path.replace("\\", "/")

            # Try reading as text (UTF-8)
            try:
                with open(full_path, "r", encoding="utf-8") as f:
                    content_text = f.read()

                    # If JSON → parse it
                    if file.endswith(".json"):
                        try:
                            files_data[rel_path] = json.loads(content_text)
                        except:
                            files_data[rel_path] = content_text
                    else:
                        files_data[rel_path] = content_text

            # If text read fails → treat as binary (image, pdf, font)
            except Exception:
                with open(full_path, "rb") as f:
                    binary_content = f.read()
                    files_data[rel_path] = base64.b64encode(binary_content).decode()

    # ----------------------------------------------------------
    # 📦 FINAL RESPONSE
    # ----------------------------------------------------------
    return {
        "status": True,
        "message": f"{req.project_name} folder fetched successfully",
        "tree": folder_tree,
        "files": files_data
    }

# --------------------------------------------------
# UPLOAD FULL FOLDER
# --------------------------------------------------
#     project_name: str = Form(...),
#     files: list[UploadFile] = File(...),
#     current_user=Depends(get_current_user),
#     db: Session = Depends(get_db)
# ):
#     user_id = current_user["user_id"]

#     project = db.query(Project).filter(
#         Project.project_name == project_name,
#         Project.user_id == user_id
#     ).first()

#     if not project:
#         return {"status": False, "message": "Project not found!"}

#     folder_path = project.folder_path
#     os.makedirs(folder_path, exist_ok=True)

#     for file in files:
#         save_path = f"{folder_path}/{file.filename}"
#         os.makedirs(os.path.dirname(save_path), exist_ok=True)
#         with open(save_path, "wb") as f:
#             f.write(await file.read())

#     return {"status": True, "message": "Folder uploaded successfully!"}

@router.post("/upload-folder")
async def upload_folder(
    project_id: int = Form(None),           
    project_name: str = Form(None),         
    files: list[UploadFile] = File(...),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user_id = current_user["user_id"]

    # 🔎 Project find by project_id (preferred)
    project = None
    if project_id:
        project = db.query(Project).filter(
            Project.id == project_id,
            Project.user_id == user_id
        ).first()

    # 🔎 If project_id not given then check by name
    if not project and project_name:
        project = db.query(Project).filter(
            Project.project_name == project_name,
            Project.user_id == user_id
        ).first()

    # ❌ If still not found
    if not project:
        return {
            "status": False,
            "message": "Project not found! Please provide valid project_id or project_name."
        }

    folder_path = project.folder_path
    os.makedirs(folder_path, exist_ok=True)

    # 💾 Save all files with folder structure (but remove duplicate project folder)
    for file in files:
        # Remove the first folder (project folder name) from the path to avoid duplication
        file_path_parts = file.filename.split('/')
        if len(file_path_parts) > 1:
            # Skip the first folder (project folder name) and join the rest
            clean_filename = '/'.join(file_path_parts[1:])
        else:
            clean_filename = file.filename
        
        save_path = f"{folder_path}/{clean_filename}"
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        with open(save_path, "wb") as f:
            f.write(await file.read())

    return {
        "status": True,
        "message": "Folder uploaded successfully!",
        "project_id": project.id,             
        "project_name": project.project_name  
    }


@router.delete("/delete")
def delete_project(
    data: DeleteProjectRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user_id = current_user["user_id"]

    # Fetch project
    project = db.query(Project).filter(
        Project.id == data.project_id,
        Project.user_id == user_id
    ).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Delete folder if exists
    # if project.folder_path and os.path.exists(project.folder_path):
    #     shutil.rmtree(project.folder_path, ignore_errors=True)

    # Delete project from DB
    db.delete(project)
    db.commit()
    
    result = []
    result.append({
         "project_id": data.project_id,
        })

    return {
        "status": True,
        "message": "Project deleted successfully",
        "data": result
    }