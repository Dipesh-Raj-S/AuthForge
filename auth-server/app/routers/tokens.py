from app.security.jwt_utils import create_jwt_token
from datetime import datetime, timezone, timedelta
from app.repositories.user_consent_repo import client_redirect_uri
from app.repositories.client_repo import get_by_client_id
from app.services.exceptions import ValidateError
from app.db.session import get_db
from sqlalchemy.orm import Session
from fastapi import APIRouter, Request, Depends, Form
from app.services.token_service import verify_auth_code_pkce

router = APIRouter()


@router.post("/token")
def token(
    grant_type: str = Form(...),
    code: str = Form(...),
    redirect_uri: str = Form(...),
    client_id: str = Form(...),
    code_verifier: str = Form(...),
    db: Session = Depends(get_db)
):
    if grant_type!="authorization_code":
        raise ValidateError("Incorrect grant_type")

    client=get_by_client_id(db,client_id)
    if not client:
        raise ValidateError("Client not found")

    registered_uri=client_redirect_uri(db,client.id)
    if not registered_uri or redirect_uri!=registered_uri.redirect_uri:
        raise ValidateError("Unauthorised redirect_uri")

    verified_record=verify_auth_code_pkce(db,code,redirect_uri,client.id,code_verifier)

    #generate access token and ID token
    if not verified_record:
        raise ValidateError("invalid authorisation code or pkce")
    
    now = datetime.now(timezone.utc)
    access_token_payload={
        "iss":"http://localhost:8000",
        "sub":str(verified_record.user_id),
        "aud": "authforge-api",
        "iat": now,
        "exp": now+timedelta(minutes=6),
        "scope": " ".join(verified_record.scope)
    }
    access_token=create_jwt_token(access_token_payload)

    id_token_payload={
        "iss":"http://localhost:8000",
        "sub":str(verified_record.user_id),
        "aud": client_id,
        "iat": now,
        "exp": now+timedelta(minutes=6),
        "nonce": verified_record.nonce
    }
    id_token=create_jwt_token(id_token_payload)

    if not access_token or not id_token:
        raise ValidateError("Error during token generation")

    return {
            "access_token": access_token,
            "token_type": "Bearer",
            "expires_in": 360,
            "id_token": id_token,
            "scope": " ".join(verified_record.scope)
        }