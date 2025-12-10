from pydantic import BaseModel


class CreateTeamRequest(BaseModel):
    name: str
    description: str | None = None

class RemoveMemberRequest(BaseModel):
    team_id: int
    member_user_id: int
