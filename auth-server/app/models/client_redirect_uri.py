"""
### Client Redirect URI Model

The `client_redirect_uris` table stores the list of redirect URLs registered by each OAuth client.

A single client can have multiple registered redirect URIs. Each URI is linked to its client using a foreign key referencing `clients.id`.
One-to-many relationship--> One client can have multiple registered redirect URIs.
**Why is it useful?**

When a user completes authentication, AuthForge redirects them back to the client application. Before redirecting, AuthForge checks whether the requested URL exactly matches one of the client's registered redirect URIs.

This prevents attackers from supplying malicious redirect URLs and stealing authorization codes.

**Example:**

For the MyTask application:
- `http://localhost:3000/callback`
- `https://mytask.com/callback`

Only registered URLs are accepted.

Imagine someone sends a request with:
redirect_uri=https://attacker.com/steal
If AuthForge accepts arbitrary redirect URLs, authorization codes could be sent to an attacker's website.
Therefore, AuthForge must verify that the requested redirect URI exactly matches one registered for that client.
"""

from sqlalchemy.orm import relationship
from uuid import uuid4
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import Column,String,ForeignKey,UniqueConstraint
from app.db.base import Base

class ClientRedirectUri(Base):
    __tablename__="client_redirect_uris"
    id=Column(UUID(as_uuid=True),primary_key=True,nullable=False,default=uuid4)
    client_id=Column(UUID(as_uuid=True),ForeignKey("clients.id"),unique=False,nullable=False)
    redirect_uri=Column(String,nullable=False)
    client=relationship("Client",back_populates="redirect_uris")
    __table_args__=(UniqueConstraint("client_id","redirect_uri",name="uq_clientid_redirecturi_constraint"),)