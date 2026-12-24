from app.models.authorization_code import AuthorizationCode
from sqlalchemy import DateTime
from uuid import UUID
from sqlalchemy.orm import Session

def create_authorisation_code_record(db:Session,code_hash:str,client_id:UUID,user_id:UUID,redirect_uri:str,scope:list[str],code_challenge:str,code_challenge_method:str,nonce:str,expires_at:DateTime,used_at:DateTime|None,created_at:DateTime):
    auth_code_record=AuthorizationCode(
        code_hash=code_hash,
        client_id=client_id,
        user_id=user_id,
        redirect_uri=redirect_uri,
        scope=scope,
        code_challenge=code_challenge,
        code_challenge_method=code_challenge_method,
        nonce=nonce,
        expires_at=expires_at,
        used_at=used_at,
        )
    db.add(auth_code_record)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(auth_code_record)
    return auth_code_record