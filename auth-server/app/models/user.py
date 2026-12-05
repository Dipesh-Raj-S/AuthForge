from uuid import uuid4

from sqlalchemy import Column, String, DateTime, Boolean, func
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base

#Tells SQLAlchemy that this class represents the PostgreSQL table named users.
#Small distinction: User is the Python class name; users is the database table name.

class User(Base):
    __tablename__="users"
    id=Column(UUID(as_uuid=True),primary_key=True,default=uuid4)
    email=Column(String(50),unique=True,nullable=False)
    password_hash=Column(String(255),nullable=False)
    name=Column(String(25),nullable=False)

    email_verified=Column(Boolean,default=False,nullable=False)
    is_active=Column(Boolean,default=True,nullable=False)

    created_at=Column(DateTime(timezone=True),server_default=func.now(),nullable=False)
    #server_default=func.now() --> PostgreSQL generates the creation timestamp.
