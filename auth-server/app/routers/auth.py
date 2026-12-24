from fastapi.responses import RedirectResponse
import secrets
from uuid import UUID
from app.services.exceptions import EmailAlreadyRegistered
from app.repositories.user_repo import get_by_id
from fastapi import Request
from app.db.session import get_db
from sqlalchemy.orm import Session
from fastapi import APIRouter, status, Depends, HTTPException
from app.schemas.auth import RegisterRequest,LoginRequest

from app.dependencies.csrf import validate_csrf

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

@router.post("/register",dependencies=[Depends(validate_csrf)],status_code=status.HTTP_201_CREATED)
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

@router.post("/login",dependencies=[Depends(validate_csrf)],status_code=status.HTTP_200_OK)
def login(data:LoginRequest,request:Request,db:Session=Depends(get_db)):
    
    user=login_user(db=db,email=data.email,password=data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    #preserving the pending authorization before clearing the session
    pending_authorization=request.session.get("pending_authorization")
    
    #clear the old session to prevent session fixation
    request.session.clear()
    request.session["user_id"] = str(user.id)#saves the logged-in user's ID into their active session
    """
    After your endpoint returns its response, the middleware:
        1. Serializes the session data.
        2. Signs it using your `SESSION_SECRET`.
        3. Adds a `Set-Cookie` header to the HTTP response and this will be stored in the user browser

    """
    """
    The session now contains:
    {
        "user_id": "a82f-91bc-..."
    }
    """
    if pending_authorization:
        redirect_url = str(request.base_url).rstrip("/") + pending_authorization
        return {
            "redirect_url": redirect_url
        }
    else:        
        return{
            "message":"Login successful",
            "email":user.email,
            "name":user.name
        }
        
@router.get("/profile",status_code=status.HTTP_200_OK)
def profile(request:Request,db:Session=Depends(get_db)):
    user_id = request.session.get("user_id") #Retrieves the user ID from the session.
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    user=get_by_id(db,UUID(user_id))
    """ 
    What if the user was deleted from PostgreSQL after logging in?
    get_by_id() would return None, and user.is_active would cause an AttributeError.
    """
    if not user:
        request.session.clear()
        #Why clear the session? 
        #Because the browser has an authenticated session referring to an account that no longer exists.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User no longer exists"
        )

    if(user.is_active):
        return{
            "email":user.email,
            "name":user.name
        }
    else:
        request.session.clear()
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User not active"
        )

@router.post("/logout",dependencies=[Depends(validate_csrf)],status_code=status.HTTP_200_OK)
def logout(request:Request):
    request.session.clear()
    return{
        "message":"user logged out successfully"
    }

@router.get("/csrf",status_code=status.HTTP_200_OK)
def csrf(request:Request):
    csrf_token=request.session.get("csrf_token")
    if not csrf_token:
        csrf_token=secrets.token_urlsafe(32)
        request.session["csrf_token"]=csrf_token
    return{
        "csrf":csrf_token
    }

@router.get("/login")
def login_page():
    return {"message": "AuthForge login page"}