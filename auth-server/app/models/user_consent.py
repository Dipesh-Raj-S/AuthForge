"""
It records which user has granted permission to which application.

Imagine:
- User: Dipesh
- Application: MyTask
- Requested scopes: openid, profile, email
"""

from uuid import uuid4
from sqlalchemy import Column, ForeignKey, Text, DateTime,func,UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from app.db.base import Base



class UserConsent(Base):
    __tablename__="user_consents"

    id=Column(UUID(as_uuid=True),primary_key=True,default=uuid4)
    user_id=Column(UUID(as_uuid=True),ForeignKey("users.id"),nullable=False)
    client_id=Column(UUID(as_uuid=True),ForeignKey("clients.id"),nullable=False)
    scopes=Column(ARRAY(Text),nullable=False)
    granted_at=Column(DateTime(timezone=True),server_default=func.now(),nullable=False)

    #It ensures that the combination of user_id and client_id is unique.
    #called a composite unique constraint because uniqueness is enforced across two columns together, not individually.
    __table_args__=(UniqueConstraint("user_id","client_id",name="uq_user_client_consent"),)