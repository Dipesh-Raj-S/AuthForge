from app.repositories.client_repo import get_by_client_id
from app.db.session import get_db
from fastapi import Depends
from sqlalchemy.orm import Session
from app.services.exceptions import ValidateError
from app.security.validation import is_redirect_uri_registered,scopes_allowed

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

    if not scopes_allowed(client, requested_scopes):
        raise ValidateError("Requested scopes not allowed")

    
    return client
