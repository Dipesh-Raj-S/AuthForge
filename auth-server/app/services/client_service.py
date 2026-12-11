from app.models.clients import ClientType
from app.services.exceptions import ClientRegistrationError
from sqlalchemy.exc import IntegrityError

from sqlalchemy.orm import Session
from app.crypto.hashing import hash_password
import secrets
from app.repositories import client_repo

def generate_client_id()->str:
    return secrets.token_urlsafe(16)

def generate_client_secret()->str:
    return secrets.token_urlsafe(32)

def hash_client_secret(secret:str)->str:
    return hash_password(secret)

def register_client(db:Session,client_name:str,redirect_uris:list[str],client_type:ClientType,allowed_scopes:list[str],allowed_grants:list[str],client_id:str | None=None):
    
    if client_id is None:
        client_id=generate_client_id()
    client_secret=None
    client_hash=None
    
    if(client_type==ClientType.CONFIDENTIAL):
        client_secret=generate_client_secret()
        client_hash=hash_client_secret(client_secret)
    elif client_type!=ClientType.PUBLIC:
        raise ValueError("Invalid Client type")
    
    if not redirect_uris:
        raise ValueError("At least one redirect URI is required")

    if len(redirect_uris)!=len(set(redirect_uris)):
        raise ValueError("Duplicate redirect URIs are not allowed")
    try:    
        client = client_repo.create_client(
            db=db,
            client_id=client_id,
            client_name=client_name,
            client_type=client_type,
            client_hash=client_hash,
            allowed_scopes=allowed_scopes,
            allowed_grants=allowed_grants,
        )
        for redirect_uri in redirect_uris:
            client_repo.add_uri(db=db,client_id=client.id,redirect_uri=redirect_uri)

        db.commit()
        db.refresh(client)
        return client,client_secret

    except IntegrityError as exc:
        db.rollback()
        raise ClientRegistrationError("Client registration violated db constraints") from exc

    except Exception:
        db.rollback()
        raise
