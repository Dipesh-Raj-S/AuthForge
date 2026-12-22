from app.models.client_redirect_uri import ClientRedirectUri
from uuid import UUID

from sqlalchemy.orm import Session
from sqlalchemy import select,update

from app.models.user_consent import UserConsent


def get_user_consent(db:Session,user_id:UUID,client_id:UUID):
    statement=select(UserConsent).where(UserConsent.user_id==user_id , UserConsent.client_id==client_id)
    return db.scalar(statement)


#consent_list=["openid", "profile", "email"]
def create_consent(db:Session,user_id:UUID,client_id:UUID,consent_list:list[str]):
    consent=UserConsent(user_id=user_id,client_id=client_id,scopes=consent_list)
    db.add(consent)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(consent)
    return consent


def update_consent(db:Session,user_id:UUID,client_id:UUID,additional_scopes:list[str]):
    already_present_consent=get_user_consent(db,user_id,client_id)
    if already_present_consent is None:
        return None
    
    l=list(already_present_consent.scopes)
    for i in additional_scopes:
        l.append(i)
    #set removes duplicates, but it doesn't guarantee the original ordering.
    #For scopes, preserving order makes debugging and testing easier.
    updated_scope = list(dict.fromkeys(l)) #This removes duplicates while preserving insertion order.
    
    statement=update(UserConsent).where(UserConsent.client_id==client_id , UserConsent.user_id==user_id).values(scopes=updated_scope)
    
    try:
        result=db.execute(statement)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return result.rowcount


def client_redirect_uri(db:Session,client_id:UUID):
    statement=select(ClientRedirectUri).where(ClientRedirectUri.client_id==client_id)
    return db.scalar(statement)