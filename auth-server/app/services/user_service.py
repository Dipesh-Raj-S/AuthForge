from sqlalchemy.exc import IntegrityError
from app.services.exceptions import EmailAlreadyRegistered
from sqlalchemy.orm import Session
from app.crypto.hashing import hash_password, verify_password
from app.repositories import user_repo
from app.crypto.hashing import DUMMY_PASSWORD_HASH
def register_user(db: Session,email:str,password:str,name: str | None=None):
    #normalise the email
    email=email.strip().lower()
    
    #checking whether the email already exists
    existing_user=user_repo.get_by_email(db,email)

    if existing_user:
        raise EmailAlreadyRegistered("Email already registered")
    
    password_hash= hash_password(password)

    #CREATE USER
    try:
        user=user_repo.create(
            db=db,
            email=email,
            password_hash=password_hash,
            name=name
        )
    except IntegrityError as exc:
        raise EmailAlreadyRegistered("Email already registed") from exc

    return user

def login_user(db: Session,email:str,password:str):
    email=email.strip().lower()
    user=user_repo.get_by_email(db,email)
    if not user:
        verify_password(password,DUMMY_PASSWORD_HASH)
        return None
    
    if not verify_password(password,user.password_hash):
        return None
    if not user.is_active:
        return None
    return user