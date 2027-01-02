from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI

from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from fastapi import Depends
import jwt
from fastapi import HTTPException, status
from app.security import verify_access_token, require_scope

# Initialize the Bearer token extractor
security=HTTPBearer()   #creates a reusable Bearer token extractor

app = FastAPI(
    title="AuthForge Resource Server",
    description="Protected APIs secured using AuthForge access tokens",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "AuthForge Resource Server"
    }

"""
- HTTPBearer: tells FastAPI to expect a Bearer token in the Authorization header.
- HTTPAuthorizationCredentials: represents the extracted credentials.
- Depends: lets FastAPI automatically run the authentication extraction before executing your endpoint.
- security: reusable security dependency.
"""

@app.get("/protected")
def protected_resource(credentials:HTTPAuthorizationCredentials=Depends(security)):
    token=credentials.credentials
    try:
        payload=verify_access_token(token)
    except:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired acceess token",
            headers={"www-Authenticate":"Bearer"}
        )
        #WWW-Authenticate: Bearer header tells the client that Bearer authentication is required.
        """
            - Someone sends a fake JWT.
            - Someone modifies the JWT payload.
            - Someone sends an expired token.
            - Someone sends a token with the wrong audience.
            PyJWT raises an InvalidTokenError (or a subclass of it).
        """
    return {
        "message": "welcome!! you accessed a protected resource.",
        "user_id":payload["sub"],
        "scope":payload.get("scope")
    }

@app.get("/profile")
def get_profile(payload: dict = Depends(require_scope("read:profile"))):
    return {
        "message": "Profile accessed successfully",
        "user_id": payload["sub"]
    }