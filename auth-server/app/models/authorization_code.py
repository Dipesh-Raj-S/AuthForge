"""
When a user successfully logs in and approves an application, AuthForge generates a temporary authorization code.

The application exchanges this code for access and ID tokens.

Think of it as a temporary ticket:
- Generated after user consent.
- Valid for only 60 seconds.
- Can be used only once.
- Stored as a SHA-256 hash, not as the raw code.
"""

from uuid import uuid4
from sqlalchemy import DateTime,Column, UUID, ForeignKey, ARRAY, Text,func,String
from app.db.base import Base

class AuthorizationCode(Base):
    __tablename__="authorization_codes"

    id=Column(UUID(as_uuid=True),primary_key=True,default=uuid4)
    code_hash=Column(String(255),nullable=False,unique=True)
    client_id=Column(UUID(as_uuid=True),ForeignKey("clients.id"),nullable=False)
    user_id=Column(UUID(as_uuid=True),ForeignKey("users.id"),nullable=False)
    redirect_uri=Column(String(500),nullable=False)
    scope=Column(ARRAY(Text),nullable=False)
    code_challenge=Column(String(128),nullable=False)#	PKCE challenge supplied by the client
    code_challenge_method=Column(String(10),nullable=False)#PKCE method, S256
    nonce=Column(String(255),nullable=True)
    expires_at=Column(DateTime(timezone=True),nullable=False)
    used_at=Column(DateTime(timezone=True),nullable=True)
    created_at=Column(DateTime(timezone=True),server_default=func.now(),nullable=False)

"""
3. Important security concepts
Why store code_hash instead of the actual code?

If someone steals a database backup, they shouldn't be able to directly use stored authorization codes.

Why used_at?

Even if a code hasn't expired, it must be rejected if it was already used.

Why code_challenge?

It supports PKCE. The client must prove possession of the original code_verifier when exchanging the code.
"""