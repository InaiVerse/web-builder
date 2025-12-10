from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, func, UniqueConstraint
from sqlalchemy.orm import relationship
from web_builder.app.db.base import Base


class Invite(Base):
    __tablename__ = "invites"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    team_id = Column(Integer, ForeignKey("teams.id", ondelete="CASCADE"), nullable=False)
    invited_by = Column(Integer, ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    invited_user_id = Column(Integer, ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)

    status = Column(String(20), default="pending")  # pending / accepted / rejected
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        UniqueConstraint('team_id', 'invited_user_id', name='unique_team_invite'),
    )
