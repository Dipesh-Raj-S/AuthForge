from sqlalchemy import select
from app.models.authorization_code import AuthorizationCode
from sqlalchemy import DateTime, update
from uuid import UUID
from sqlalchemy.orm import Session
from datetime import datetime, timezone

def create_authorisation_code_record(db:Session,code_hash:str,client_id:UUID,user_id:UUID,redirect_uri:str,scope:list[str],code_challenge:str,code_challenge_method:str,nonce:str,expires_at:DateTime,used_at:DateTime|None):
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

def get_authorisation_code_record(db:Session,code_hash:str,client_id:UUID):
    statement=select(AuthorizationCode).where(AuthorizationCode.code_hash==code_hash , AuthorizationCode.client_id==client_id)
    return db.scalar(statement)

#Atomic update of authorisation_code used -- prevents race condition
#safer than separately reading used_at and then updating it
def mark_authorisation_code_used(db:Session,auth_code_id:UUID):
    statement=update(AuthorizationCode).where(AuthorizationCode.id==auth_code_id,
                                        AuthorizationCode.used_at.is_(None),
                                        AuthorizationCode.expires_at > datetime.now(timezone.utc)
                                        ).values(used_at=datetime.now(timezone.utc))
    result=db.execute(statement)
    db.commit()

    return result.rowcount==1
    #- True: Exactly one record was updated. The code was successfully consumed.
    #- False: No record was updated. It may already have been used or expired.
                                        