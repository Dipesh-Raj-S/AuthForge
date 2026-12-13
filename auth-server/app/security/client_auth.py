from app.models.clients import ClientType
from app.crypto.hashing import verify_password, DUMMY_PASSWORD_HASH
from app.repositories import client_repo
from app.db.session import get_db
from sqlalchemy.orm import Session
from app.services.exceptions import OAuthError
import binascii
import base64

from fastapi import Request, Depends

def parse_basic_header(header: str | None) -> tuple[str, str] | None:
    #header = "Basic Y2xpZW50OnNlY3JldA=="
    if not header:
        return None
    head=header.split()
    if len(head)!= 2 or head[0].lower() != "basic":
        return None

    try:
        decoded=base64.b64decode(head[1],validate=True).decode("utf-8")
        #base64.b64decode() returns bytes. and then we concert to utf(Unicode Transformation Format)
        """
        2. Why validate=True?
        Without validate=True, Python's Base64 decoder can ignore certain invalid characters instead of rejecting malformed input.
        With validate=True, malformed Base64 is rejected with an exception.
        This matters because authentication data must be parsed strictly. We don't want malformed credentials being silently interpreted.
        """
            #decoded="client_id:client_secret"
        if ":" not in decoded:
            return None
        client_id,client_secret=decoded.split(":",1) #The 1 means split only at the first colon.
        if not client_id or not client_secret:
            return None
        return client_id,client_secret
    except(binascii.Error, UnicodeDecodeError, ValueError):
        return None

#This function will authenticate the application making a request to AuthForge.
"""
Input	                Purpose
request: Request	Read the Authorization header
db: Session	        Look up the client in PostgreSQL
client_id	        Identify the application
client_secret	    Verify confidential clients
"""
async def authenticate_client(request:Request,db:Session=Depends(get_db)):
    auth_header=request.headers.get("Authorization")
    #print(auth_header)
    #Think of form as a collection of fields submitted by the application.
    form =await request.form()

    # Case 1: Basic authentication
    if auth_header is not None:
        credentials=parse_basic_header(auth_header)

        if credentials is None:
            raise OAuthError(
                    error="invalid_client",
                    description="Client authentication failed",
                    status_code=401
                )
        client_id, client_secret = credentials
    # Case 2: Form authentication
    else:
        client_id =form.get("client_id")
        client_secret= form.get("client_secret")
    
    #missing client info
    if not client_id:
        raise OAuthError(
            error="invalid_request",
            description="Client identification is required",
            status_code=400
        )

    client=client_repo.get_by_client_id(db,client_id)

    if client is None:
        verify_password(client_secret,DUMMY_PASSWORD_HASH)
        raise OAuthError(
            error="invalid_client",
            description="Client authentication failed",
            status_code=401
        )
    
    #reject inactive clients
    if not client.is_active:
        raise OAuthError(
            error="invalid_client",
            description="Client authentication failed",
            status_code=401
        )
    
    #Public client
    if client.client_type==ClientType.PUBLIC:
        if client_secret is not None:
            raise OAuthError(
                error="invalid_client",
                description="Client authentication failed",
                status_code=401
            )

    #Confidential client
    else:
        if not client_secret or not client.client_secret_hash:
            raise OAuthError(
                error="invalid_client",
                description="Client authentication failed",
                status_code=401
            )
        if not verify_password(client_secret or "",client.client_secret_hash):
            raise OAuthError(
                error="invalid_client",
                description="Client authentication failed",
                status_code=401
            )
    grant_type = form.get("grant_type")

    if grant_type and grant_type not in client.allowed_grants:
        raise OAuthError(
            error="unauthorized_client",
            description="Client is not authorized to use this grant type",
            status_code=400
        )
    return client