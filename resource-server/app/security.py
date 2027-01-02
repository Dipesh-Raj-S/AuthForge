from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

import jwt

JWKS_URL = "http://localhost:8000/.well-known/jwks.json"

jwks_client = jwt.PyJWKClient(JWKS_URL)#- PyJWKClient creates a client that retrieves and caches public signing keys.

def verify_access_token(token: str):
    signing_key = jwks_client.get_signing_key_from_jwt(token)#This reads the JWT header, extracts its kid, and finds the corresponding public key from AuthForge's JWKS.

    payload = jwt.decode(
        token,
        signing_key.key,
        algorithms=["RS256"],
        issuer="http://localhost:8000",
        audience="authforge-api"
    )
    """ 
    Parameter	                    Purpose
    token           	        Access token received from the client
    signing_key.key	            Public key used to verify the signature
    "algorithms=[""RS256""]"	Only accepts RS256
    issuer	                    checks that AuthForge issued the token
    audience    	            Checks that the token targets our Resource Server
    """
    #If verification succeeds, we get the decoded JWT claims.
    return payload

    """
    RETURNED PAYLOAD HAS
    - sub: user ID
    - iss: issuer
    - aud: intended audience
    - scope: permissions
    - exp: expiration timestamp
    """
    """
    PyJWT:
1. Decodes the JWT header and payload.
2. Verifies the signature using the public key.
3. Checks the issuer.
4. Checks the audience.
5. Checks expiration by default.
If verification succeeds, it returns the decoded payload.

If verification fails, it raises an exception.
    """
security = HTTPBearer()

def require_scope(required_scope: str):

    def scope_checker(credentials: HTTPAuthorizationCredentials = Depends(security)):
        token = credentials.credentials

        try:
            payload = verify_access_token(token)
        except jwt.InvalidTokenError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired access token",
                headers={"WWW-Authenticate": "Bearer"}
            )

        token_scopes = payload.get("scope", "").split()

        if required_scope not in token_scopes:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )

        return payload

    return scope_checker