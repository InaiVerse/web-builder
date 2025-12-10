from pydantic import BaseModel
from typing import List, Optional

# -------------------------------
# CREATE PROJECT SCHEMA
# -------------------------------
# class ProjectCreate(BaseModel):
#     project_name: str


class ProjectResponse(BaseModel):
    message: str
    project_id: int
    project_name: str

    class Config:
        from_attributes = True     # Pydantic v2 fix


# -------------------------------
# GET PROJECT LIST SCHEMA
# -------------------------------
class UserProjectListRequest(BaseModel):
    user_id: int


class ProjectList(BaseModel):
    project_id: int
    project_name: str


class UserProjectListResponse(BaseModel):
    status: bool
    message: str
    projects: List[ProjectList]

    class Config:
        from_attributes = True


# class ProjectCreate(BaseModel):
#     project_name: str
#     project_type: str

class ProjectCreate(BaseModel):
    project_name: str
    project_type: str
    code: Optional[str] = None

class ProjectFetchRequest(BaseModel):
    project_id: int
    project_name: str
    project_type: Optional[str] = None
    
class DeleteProjectRequest(BaseModel):
    project_id: int


class ProjectJoin(BaseModel):
    project_name: str
    code: str

class ProjectExit(BaseModel):
    project_name: str