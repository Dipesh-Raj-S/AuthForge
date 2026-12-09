#The repository knows how to communicate with PostgreSQL. It doesn't decide whether registration is allowed.

from uuid import UUID
from app.models.user import User
from sqlalchemy import select
from sqlalchemy.orm import Session
def get_by_email(db: Session,email:str):
    statement=select(User).where(User.email==email)
    return db.scalar(statement)
    #runs the query and returns a single scalar value (the first column of the first row)
    # instead of a row tuple or list of rows
    #it is equivalent to 
    """
    SELECT *
    FROM users
    WHERE email = 'dipesh@example.com';
    """

def create(db:Session,email:str,password_hash:str,name:str | None=None):
    user=User(email=email,password_hash=password_hash,name=name)
    db.add(user)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(user)
    return user

def get_by_id(db:Session,user_id:UUID):
    statement=select(User).where(User.id==user_id)
    return db.scalar(statement)