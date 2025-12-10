from fastapi import APIRouter, Depends, HTTPException,Body
from sqlalchemy.orm import Session
from web_builder.app.db.session import get_db
from web_builder.app.core.dependencies import get_current_user
from web_builder.app.schemas.invite import InviteRequest, AcceptInviteRequest, TeamInviteListRequest, RejectInviteResponse,TeamMembersRequest
from web_builder.app.models.team import TeamMember, Team
from web_builder.app.models.invite import Invite
from web_builder.app.models.user import User

router = APIRouter(prefix="/invite", tags=["Invites"])

@router.post("/")
def invite_user(
    data: InviteRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    inviter_id = current_user["user_id"]
    team_id = data.team_id

    # 1️⃣ Check if inviting user is admin for this team
    member = db.query(TeamMember).filter_by(
        team_id=team_id,
        user_id=inviter_id
    ).first()

    if not member or member.role != "admin":
        raise HTTPException(status_code=403, detail="Only admin can invite users")

    # 2️⃣ Find invited user by username or email
    invited_user = db.query(User).filter(
        (User.username == data.username_or_email) | 
        (User.email == data.username_or_email)
    ).first()

    if not invited_user:
        raise HTTPException(status_code=404, detail="User not found")

    # 3️⃣ Check if already member
    already_member = db.query(TeamMember).filter_by(
        team_id=team_id,
        user_id=invited_user.user_id
    ).first()

    if already_member:
        raise HTTPException(status_code=400, detail="User already a member")

    # 4️⃣ Check existing pending invite
    existing_invite = db.query(Invite).filter_by(
        team_id=team_id,
        invited_user_id=invited_user.user_id,
        status="pending"
    ).first()

    if existing_invite:
        raise HTTPException(status_code=400, detail="Invite already sent")

    # 5️⃣ Create invite
    invite = Invite(
        team_id=team_id,
        invited_by=inviter_id,
        invited_user_id=invited_user.user_id,
        status="pending"
    )
    db.add(invite)
    db.commit()
    db.refresh(invite)

    return {
        "status": True,
        "message": "Invitation sent successfully",
        "data": {
            "invite_id": invite.id,
            "team_id": invite.team_id,
            "invited_by": invite.invited_by,
            "invited_user_id": invite.invited_user_id,
            "status": invite.status
        }
    }

@router.post("/accept")
def accept_invite(
    data: AcceptInviteRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user_id = current_user["user_id"]
    invite_id = data.invite_id
    team_id = data.team_id

    # 1️⃣ Find invite
    invite = db.query(Invite).filter_by(
        id=invite_id,
        team_id=team_id
    ).first()

    if not invite:
        raise HTTPException(status_code=404, detail="Invite not found for this team")

    # 2️⃣ Validate ownership
    if invite.invited_user_id != user_id:
        raise HTTPException(status_code=403, detail="You cannot accept this invite")

    # 3️⃣ Check invite status
    if invite.status != "pending":
        raise HTTPException(status_code=400, detail="Invite is already processed")

    # 4️⃣ Already member check
    existing_member = db.query(TeamMember).filter_by(
        team_id=team_id,
        user_id=user_id
    ).first()

    if existing_member:
        raise HTTPException(
            status_code=400,
            detail="Already a member of this team"
        )

    # 5️⃣ Add member
    new_member = TeamMember(
        team_id=team_id,
        user_id=user_id,
        role="member"
    )
    db.add(new_member)

    # 6️⃣ Update invite status
    invite.status = "accepted"
    db.commit()
    db.refresh(invite)

    return {
        "status": True,
        "message": "Invitation accepted successfully",
        "data": {
            "invite_id": invite.id,
            "team_id": team_id,
            "user_id": user_id,
            "role": "member",
            "invite_status": invite.status
        }
    }


@router.get("/invited-members")
def get_team_invited_members(
    request_data: TeamInviteListRequest = Body(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    team_id = request_data.team_id

    # 1️⃣ Team exists?
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")

    # 2️⃣ User is member of this team?
    is_member = db.query(TeamMember).filter(
        TeamMember.team_id == team_id,
        TeamMember.user_id == current_user["user_id"]
    ).first()

    if not is_member:
        raise HTTPException(status_code=403, detail="You are not a member of this team")

    # 3️⃣ Fetch invite list for this team
    invites = (
        db.query(Invite, User)
        .join(User, Invite.invited_user_id == User.user_id)
        .filter(Invite.team_id == team_id)
        .all()
    )

    result = []
    for invite, user in invites:
        result.append({
            "invite_id": invite.id,
            "team_id": invite.team_id,
            "invited_user_id": invite.invited_user_id,
            "invited_user_name": user.username,
            "email": user.email,
            "status": invite.status,
            "created_at": invite.created_at
        })

    return {
        "status": "success",
        "message": "Invite member list fetched successfully",
        "team_id": team_id,
        "data": result
    }


@router.post("/reject", response_model=RejectInviteResponse)
def reject_invite(
    data: AcceptInviteRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user_id = current_user["user_id"]
    invite_id = data.invite_id
    team_id = data.team_id

    # 1️⃣ Find invite for this team
    invite = db.query(Invite).filter_by(
        id=invite_id,
        team_id=team_id
    ).first()

    if not invite:
        raise HTTPException(status_code=404, detail="Invite not found for this team")

    # 2️⃣ Ensure it belongs to current user
    if invite.invited_user_id != user_id:
        raise HTTPException(status_code=403, detail="Unauthorized to reject this invite")

    # 3️⃣ Check already processed
    if invite.status != "pending":
        raise HTTPException(status_code=400, detail="Invite already processed")

    # 4️⃣ Reject invite
    invite.status = "rejected"
    db.commit()
    db.refresh(invite)

    return {
        "status": True,
        "message": "Invitation rejected successfully",
        "data": {
            "invite_id": invite.id,
            "team_id": invite.team_id,
            "user_id": user_id,
            "invite_status": invite.status
        }
    }


@router.get("/members")
def get_all_team_members(
    request_data: TeamMembersRequest = Body(...),    # body ma team_id
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)   # token header ma
):
    team_id = request_data.team_id

    # 1️⃣ Team exists?
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")

    # 2️⃣ Check if requester is member of this team
    is_member = db.query(TeamMember).filter(
        TeamMember.team_id == team_id,
        TeamMember.user_id == current_user["user_id"]
    ).first()

    if not is_member:
        raise HTTPException(status_code=403, detail="You are not a member of this team")

    # 3️⃣ Fetch all team members
    members = (
        db.query(TeamMember, User)
        .join(User, User.user_id == TeamMember.user_id)
        .filter(TeamMember.team_id == team_id)
        .all()
    )

    result = []
    for member, user in members:
        result.append({
            "member_id": member.id,
            "user_id": user.user_id,
            "username": user.username,
            "email": user.email,
            "role": member.role,        # admin/member
            "added_at": member.added_at
        })

    return {
        "status": "success",
        "message": "Team members fetched successfully",
        "team_id": team_id,
        "data": result
    }










