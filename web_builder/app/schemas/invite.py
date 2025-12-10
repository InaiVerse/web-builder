from pydantic import BaseModel

class InviteRequest(BaseModel):
    team_id: int
    username_or_email: str

class AcceptInviteRequest(BaseModel):
    invite_id: int
    team_id: int

class TeamInviteListRequest(BaseModel):
    team_id: int
    
class RejectInviteResponse(BaseModel):
    status: bool
    message: str
    data: dict

class TeamMembersRequest(BaseModel):
    team_id: int