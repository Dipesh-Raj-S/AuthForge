from app.repositories.client_repo import get_by_client_id
import hmac
import base64
from starlette.status import HTTP_404_NOT_FOUND, HTTP_401_UNAUTHORIZED
from app.services.exceptions import ValidateError
import hashlib
from app.repositories.authorisation import get_authorisation_code_record, mark_authorisation_code_used
from uuid import UUID
from sqlalchemy.orm import Session
from datetime import datetime, timezone

#pkce_code_verifier: Challenge independently calculated from the verifier received from the frontend.
#auth_code_rec.code_challenge: Challenge originally stored when /authorize was called.

def verify_auth_code_pkce(db:Session,auth_code_received:str,redirect_uri:str,client_id:UUID,code_verifier:str):
    #hashing the received authoorixation code
    code_hash=hashlib.sha256((auth_code_received.encode("utf-8"))).hexdigest()
    
    auth_code_rec=get_authorisation_code_record(db,code_hash,client_id)
    if not auth_code_rec:
        raise ValidateError("Authorization code not found")
    
    if auth_code_rec.redirect_uri!=redirect_uri:
        raise ValidateError("redirect_uri mismatch")
    
    #verifying the pkce 
    verifier_hash = hashlib.sha256(code_verifier.encode("utf-8")).digest() #Calculate SHA-256 hash
    pkce_code_verifier = base64.urlsafe_b64encode(verifier_hash).rstrip(b"=").decode("ascii") #Convert hash into Base64URL
    #Compare the challenges
    if not hmac.compare_digest(pkce_code_verifier,auth_code_rec.code_challenge):
        raise ValidateError("Unauthorised PKCE code")
    #Why hmac.compare_digest() instead of ==?
    #It performs a constant-time comparison, helping avoid timing-based information leakage.
    
    if auth_code_rec.used_at is not None:
        raise ValidateError("authorization code already used")

    if auth_code_rec.expires_at <= datetime.now().time(timezone.utc):
        raise ValidateError("authorization code expired")
    
    client=get_by_client_id(db,client_id)
    if not mark_authorisation_code_used(db,client.id):
        raise ValidateError("authorization code already used")
    
    return auth_code_rec