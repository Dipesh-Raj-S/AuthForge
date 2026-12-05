#This model represents applications that use AuthForge for authentication
# for example, our future React demo clien like myTask

from sqlalchemy import Text
from app.db.base import Base
from uuid import uuid4

from sqlalchemy import Column, String, DateTime, Boolean, func
from sqlalchemy.dialects.postgresql import UUID,ARRAY


class Client(Base):
    __tablename__="clients"
    
    id=Column(UUID(as_uuid=True),primary_key=True,default=uuid4)
    client_id=Column(String(25),unique=True,nullable=False)
    client_name=Column(String(100),nullable=False)
    client_type=Column(String(20),nullable=False)# public and confidential
    #public	--> Browser-based React application
    #confidential --> Backend application capable of protecting secrets
    client_secret_hash=Column(String(255),nullable=True) #allow NULL because public clients cannot securely store a secret.
    allowed_scopes=Column(ARRAY(Text),nullable=False,default=list)
    allowed_grants=Column(ARRAY(Text),nullable=False,default=list)#OAuth grant types an application is allowed to use.["authorization_code", "refresh_token"]
    #authorization_code: Application can exchange an authorization code for tokens.
    #refresh_token: Application can use a refresh token to obtain new access tokens.

    is_active=Column(Boolean,nullable=False,default=True)
    #Determines whether AuthForge allows this client to operate.
    #Examples:
        #- True: Client is active.
        #- False: Client has been disabled.
    created_at=Column(DateTime(timezone=True),server_default=func.now(),nullable=False)
