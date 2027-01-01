from app.security.jwt_utils import JWKS
from fastapi import APIRouter
router=APIRouter()

@router.get("/.well-known/jwks.json")
def get_jwks():
    return JWKS
