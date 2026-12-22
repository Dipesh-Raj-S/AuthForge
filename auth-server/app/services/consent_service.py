from sqlalchemy.orm import Session
from app.repositories.user_consent_repo import get_user_consent
from uuid import UUID


def check_existing_consent(db:Session,user_id:UUID,client_id:UUID,requested_scopes:list[str]):
    current_user_consent=get_user_consent(db,user_id,client_id)
    if not current_user_consent:
        return True #consent required
    if set(requested_scopes).issubset(current_user_consent.scopes):
        return False #consent not required"
    return True #consent required

def get_new_scopes(db:Session,user_id:UUID,client_id:UUID,requested_scopes:list[str]):
    current_user_consent=get_user_consent(db,user_id,client_id)
    if not current_user_consent:
        return requested_scopes

    l=[]
    for i in requested_scopes:
        if i not in current_user_consent.scopes:
            l.append(i)
    return l



def save_user_consent():
    pass