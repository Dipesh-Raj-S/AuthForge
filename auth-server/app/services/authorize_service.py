from app.repositories.authorisation import create_authorisation_code_record
from uuid import UUID
from starlette.status import HTTP_204_NO_CONTENT
from sqlalchemy import null
from app.repositories.user_consent_repo import client_redirect_uri
from app.models.clients import Client
from app.repositories.client_repo import get_by_client_id
from app.db.session import get_db
from fastapi import Depends, Request
from sqlalchemy.orm import Session
from app.services.exceptions import ValidateError
from app.security.validation import is_redirect_uri_registered,scopes_allowed
import secrets
import hashlib
from datetime import datetime,timedelta,timezone
import re

def validate_request(client_id:str,redirect_uri:str,response_type:str,scope:str,state:str,nonce:str,code_challenge:str,code_challenge_method:str,db:Session):
    if not client_id:
        raise ValidateError("Client_id missing")
    client=get_by_client_id(db,client_id)
    if not client:
        raise ValidateError("Client not found")
    if client.is_active==False:
        raise ValidateError("Client is inactive")
    
    # redirect_uri_client=get_redirect_uri(db,client.client_id)
    # if redirect_uri not in redirect_uri_client:
    #     raise ValidateError("Mismatch in redirect_uri")
    if not is_redirect_uri_registered(client,redirect_uri):
        raise ValidateError("Mismatch in redirect_uri")

    if response_type!="code":
        raise ValidateError("Incorrect response_type")
    if scope is None:
        raise ValidateError("requestd Scope is none")

    requested_scopes = scope.split()

    if "openid" not in requested_scopes:
        raise ValidateError("openid scope is required")

    if not code_challenge:
        raise ValidateError("code_challenge is missing")

    if code_challenge_method!="S256":
        raise ValidateError("Authforge does not support any other method except S256")

    if not re.fullmatch(r"[A-Za-z0-9_-]{43}", code_challenge):
        raise ValidateError("Invalid code challenge")
    

    #Is this client even allowed to request these scopes?
    if not scopes_allowed(client, requested_scopes):
        raise ValidateError("Requested scopes not allowed")

    
    return client

def authorisation_code_service(request:Request,client:Client,redirect_uri:str,effective_scopes:list[str],code_challenge:str,code_challenge_method:str,nonce:str,db:Session):
    
    auth_code=secrets.token_urlsafe(32)
    auth_code_hash=hashlib.sha256((auth_code.encode("utf-8"))).hexdigest()

    user_id=request.session.get("user_id")
    pending_auth=request.session.get("pending_authorization")
    if not user_id or not pending_auth:
        raise ValidateError("user_id missing or no pending authorization")
    
    try:
        user_id=UUID(user_id)
    except (ValueError, TypeError):
        raise ValidateError("Invalid session userID")

    redirect_uri_fromdb=client_redirect_uri(db,client.id)

    if not redirect_uri_fromdb or redirect_uri_fromdb.redirect_uri != redirect_uri:
        raise ValidateError("unauthorised redirect uri")

    try:
        authcode=create_authorisation_code_record(
            db,
            code_hash=auth_code_hash,
            client_id=client.id,
            user_id=user_id,
            redirect_uri=redirect_uri_fromdb.redirect_uri,
            scope=effective_scopes,
            code_challenge=code_challenge,
            code_challenge_method=code_challenge_method,
            nonce=nonce,
            expires_at=datetime.now(timezone.utc)+timedelta(seconds=60),
            used_at=None,
        )
        
        return auth_code
        
    except:
        raise