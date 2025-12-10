from pydantic import BaseModel

class SocialLoginRequest(BaseModel):
    username: str
    email: str
    social_id: str
    picture: str | None = None
