"""
1. What does this model do?
A refresh token allows an application to obtain a new access token without asking the user to log in again.

Imagine:
1. You log in to MyTask.
2. AuthForge issues an access token valid for 15 minutes.
3. After 15 minutes, the access token expires.
4. MyTask uses its refresh token to request a new access token.
5. AuthForge issues a new refresh token and invalidates the old one.
This process is called Refresh Token Rotation.

-- Understand token families--
This is the most interesting part.
Refresh token rotation
RT1

Initial refresh token · Family F1

Used → RT1 marked as used
RT2

New refresh token · Family F1

Used → RT2 marked as used
RT3

New refresh token · Family F1


Security event
If someone tries to reuse RT1, AuthForge detects token reuse and revokes the entire family F1.

Why family_id?

It lets AuthForge identify all refresh tokens belonging to the same token chain without repeatedly walking through parent-child relationships.

Why parent_token_id?

It records which refresh token generated the current one. This preserves the rotation history.

"""

from uuid import uuid4
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import Column, String, ForeignKey, ARRAY,func,DateTime, Text
from app.db.base import Base

class RefreshToken(Base):
    __tablename__="refresh_tokens"

    id=Column(UUID(as_uuid=True),primary_key=True,default=uuid4)
    token_hash=Column(String(255),unique=True,nullable=False)
    client_id=Column(UUID(as_uuid=True),ForeignKey("clients.id"),nullable=False)
    user_id=Column(UUID(as_uuid=True),ForeignKey("users.id"),nullable=False)
    scope=Column(ARRAY(Text),default=list,nullable=False)
    family_id=Column(UUID(as_uuid=True),index=True,nullable=False)
    """
     One important SECURITY takeaway
    Suppose RT1 is stolen and an attacker tries to use it after RT1 has already been rotated into RT2.
    AuthForge detects that RT1 was already used and can revoke every token sharing its family_id.
    That's why we created an index on family_id: finding and revoking the entire family becomes efficient.
    """
    #Notice that family_id is not a foreign key. It's a shared identifier used to group tokens.
    parent_token_id=Column(UUID(as_uuid=True),ForeignKey("refresh_tokens.id"),nullable=True)#self-referencing foreign key
    expires_at=Column(DateTime(timezone=True),nullable=False)
    used_at=Column(DateTime(timezone=True),nullable=True)
    revoked_at=Column(DateTime(timezone=True),nullable=True)
    created_at=Column(DateTime(timezone=True),server_default=func.now(),nullable=False)

"""
A. family_id versus parent_token_id

These two columns have different purposes.

Example:
Token	family_id	parent_token_id
RT1	    F1          	NULL
RT2	    F1          	RT1's ID
RT3 	F1          	RT2's ID
"""