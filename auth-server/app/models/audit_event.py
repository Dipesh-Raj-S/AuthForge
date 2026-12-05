"""
What does this model do?
The audit_events table maintains a record of important security-related activities happening inside AuthForge.

Think of it as a security activity register.

For example, suppose someone tries to log in with an incorrect password. AuthForge records that event.

Other examples:
- LOGIN_FAILURE — Someone entered incorrect login credentials.
- CODE_REPLAY — Someone tried using an authorization code more than once.
- PKCE_FAILURE — PKCE verification failed.
- REFRESH_REUSE — An already-used refresh token was presented again.
- TOKEN_REVOKED — A token was revoked.
2. Columns we'll implement
Column	Purpose
id	UUID primary key
event_type	Type of security event
user_id	FK referencing users.id
client_id	FK referencing clients.id
ip	IP address associated with the event
details	Additional event information in JSONB format
created_at	When the event occurred


Example record:

Audit event (LOGIN_FAILURE)
Field	Example
event_type	LOGIN_FAILURE
user_id	UUID-123
client_id	UUID-456
ip	192.168.1.10
details	{"reason": "invalid_password"}
created_at	2026-12-05 18:00:00
"""

from sqlalchemy.dialects.postgresql import JSONB
from uuid import uuid4
from sqlalchemy import Column, UUID, String, ForeignKey, DateTime, func
from app.db.base import Base

class AuditEvent(Base):
    __tablename__="audit_events"
    id=Column(UUID(as_uuid=True),primary_key=True,default=uuid4)
    event_type=Column(String(50),nullable=False)
    user_id=Column(UUID(as_uuid=True),ForeignKey("users.id"),nullable=True)
    client_id=Column(UUID(as_uuid=True),ForeignKey("clients.id"),nullable=True)
    ip=Column(String(45),nullable=True)
    details=Column(JSONB,nullable=False,default=dict)
    created_at=Column(DateTime(timezone=True),server_default=func.now(),nullable=False)