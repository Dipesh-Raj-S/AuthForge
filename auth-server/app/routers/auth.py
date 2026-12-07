from app.services.exceptions import EmailAlreadyRegistered

from app.db.session import get_db
from sqlalchemy.orm import Session
from fastapi import APIRouter, status, Depends, HTTPException
from app.schemas.auth import RegisterRequest,LoginRequest

from app.services.user_service import register_user,login_user
#Think of APIRouter as a mini FastAPI application that groups related endpoints together.
router=APIRouter()

"""
1. Request arrives
POST /register
2. get_db() executes
Creates db = SessionLocal()
3. yield db
FastAPI injects the session into your endpoint.
4. Request processing
Router → Service → Repository → Database
5. Request finishes
finally executes → db.close()
"""
#FastAPI provides Depends() for dependency injection.
#FastAPI sees Depends(get_db) and automatically calls get_db() for the request.
#We don't manually create a session inside every endpoint.
"""
POST /register
       │
       ▼
  FastAPI Router
       │
       ├── Validate request (Pydantic)
       ├── Receive db using Depends(get_db)
       │
       ▼
  register_user(db, ...)
       │
       ├── Check existing email
       ├── Hash password
       │
       ▼
  user_repo.create(db, ...)
       │
       ├── Insert user
       ├── Commit
       └── Return user
"""

@router.post("/register",status_code=status.HTTP_201_CREATED)
def regiter(data: RegisterRequest,db: Session=Depends(get_db)):
    try:
        user=register_user(db=db,email=data.email,password=data.password,name=data.name) 
    except EmailAlreadyRegistered:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail="Email already registered"
        )
    return{
        "message":"User registered successfully",
        "email":user.email,
        "name":user.name
    }

@router.post("/login",status_code=status.HTTP_200_OK)
def login(data:LoginRequest,db:Session=Depends(get_db)):
    
    user=login_user(db=db,email=data.email,password=data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    return{
        "message":"Login successful",
        "email":user.email,
        "name":user.name
    }
            