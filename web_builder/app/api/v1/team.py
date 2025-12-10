from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import uuid4
import os
from web_builder.app.db.session import get_db
from web_builder.app.models.team import Team, TeamMember
from web_builder.app.schemas.team import CreateTeamRequest,RemoveMemberRequest
from web_builder.app.core.dependencies import get_current_user
import re

def slugify(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")



router = APIRouter(prefix="/teams", tags=["Teams"])

PROJECTS_ROOT = "E:/today-2-12/website-builder-api/static/teams"

@router.post("/create-team")
def create_team(
    request: CreateTeamRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):

    # 1. Create team record first
    new_team = Team(
        name=request.name,
        description=request.description,
        created_by=current_user["user_id"],
        folder_path=""   # will update later
    )
    db.add(new_team)
    db.commit()
    db.refresh(new_team)

    # Clean team name (remove spaces)
    cleaned_name = request.name.replace(" ", "_")

    # 2. Create unique folder path using team_id
    folder_path = f"./static/teams/{new_team.id}_{cleaned_name}"
    os.makedirs(folder_path, exist_ok=True)

    # 3. Update folder path in DB
    new_team.folder_path = folder_path
    db.commit()

    # 4. Add team creator as admin
    admin_member = TeamMember(
        team_id=new_team.id,
        user_id=current_user["user_id"],
        role="admin"
    )
    db.add(admin_member)
    db.commit()

    # 5. Final JSON Response
    return {
        "status": "true",
        "message": "Team created successfully",
        "data": {
            "team_id": str(new_team.id),
            "name": new_team.name,
            "description": new_team.description,
            "folder_path": new_team.folder_path,
            "role": "admin"
        }
    }


@router.delete("/member/remove")
def remove_member(
    data: RemoveMemberRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    admin_id = current_user["user_id"]
    team_id = data.team_id
    member_user_id = data.member_user_id

    # 1️⃣ Check if current user is admin
    admin_record = db.query(TeamMember).filter_by(
        team_id=team_id,
        user_id=admin_id
    ).first()

    if not admin_record or admin_record.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admin can remove team members"
        )

    # 2️⃣ Prevent admin removing themselves
    if admin_id == member_user_id:
        raise HTTPException(
            status_code=400,
            detail="Admin cannot remove themselves from the team"
        )

    # 3️⃣ Check if member exists
    member = db.query(TeamMember).filter_by(
        team_id=team_id,
        user_id=member_user_id
    ).first()

    if not member:
        raise HTTPException(
            status_code=404,
            detail="Member not found in team"
        )

    # 4️⃣ Optional: Prevent admin removing another admin
    if member.role == "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin cannot remove another admin"
        )

    # 5️⃣ Delete member
    db.delete(member)
    db.commit()

    return {
        "status": True,
        "message": "Member removed successfully",
        "data": {
            "team_id": team_id,
            "removed_user_id": member_user_id,
            "removed_by": admin_id
        }
    }
