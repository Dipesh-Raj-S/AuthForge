from fastapi import FastAPI
from app.config import settings
from starlette.middleware.sessions import SessionMiddleware
from app.routers.auth import router as auth_router
from app.routers.authorize import router as authorise_router
from app.routers.consent import router as consent_router
from app.routers.tokens import router as token_router
from app.routers.jwks import router as jwks_router


from fastapi import Request
from fastapi.responses import JSONResponse
from app.services.exceptions import OAuthError

from fastapi.middleware.cors import CORSMiddleware

app=FastAPI(title=settings.app_name,description="OAuth 2.0 and OpenID Connect Authorization Server", version=settings.app_version)

#"When an OAuthError exception occurs anywhere in this application, 
# use the function immediately below to handle it."
#Notice that we're registering a handler for our custom OAuthError, not every Python exception.
#request	The incoming HTTP request
#exc	The actual exception that was raised
# exc.error = "invalid_client"
# exc.description = "Client authentication failed"
# exc.status_code = 401
#request is useful because we can inspect headers sent by the application.

###REGISTERING THE HANDLER--USED Whenever a route, dependency, or service raises an OAuthError

@app.exception_handler(OAuthError)
async def oauth_exception_handler(
    request: Request,
    exc: OAuthError
):
    #HTTP response headers.
    #Tells browsers and intermediary caches not to store this response.Cache-control:..
    #An older compatibility header that reinforces the no-cache behavior.Pragma:..
    
    # Preventing response caching - Creates HTTP response headers that instruct clients and intermediaries not to store the response.

    headers = {
        "Cache-Control": "no-store",
        "Pragma": "no-cache"
    }

    # Basic authentication challenge
    auth_header = request.headers.get("Authorization", "")

    if auth_header.lower().startswith("basic ") and exc.status_code == 401:
        headers["WWW-Authenticate"] = "Basic"
        #This tells the client that Basic authentication is the authentication scheme being challenged.

    #Constructing the HTTP response
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.error,
            "error_description": exc.description
        },
        headers=headers
    )
    """
    status_code	    HTTP status, e.g. 401
    content	        JSON response body
    headers	        HTTP response headers
    """

## MIDDLEWARE
"""
Middleware ordering matters: Starlette builds a middleware stack, and the last middleware added is the outermost user middleware.
This arrangement lets session handling run inside CORS handling.
"""
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173","http://localhost:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
"""
Cross-Origin Resource Sharing (CORS).
Your frontend runs at: http://localhost:5174
Your backend runs at: http://localhost:8000
Although both use localhost, their ports differ. Therefore, they are different origins.
Browsers enforce the Same-Origin Policy. This prevents JavaScript running on one origin from freely accessing responses from another origin.
CORS allows your backend to explicitly tell the browser which origins can access its responses.

- allow_origins: Only the listed frontend origin is allowed.
- allow_credentials=True: Allows browser requests to include cookies.
- allow_methods=["*"]: Allows all HTTP methods.
- allow_headers=["*"]: Allows all request headers, including your X-CSRF-Token.

CORS is a browser access-control mechanism, not authentication or CSRF protection. It doesn't replace your existing CSRF validation.
"""

#Starlette's session cookie is signed, not encrypted. Don't put passwords or secrets in it.

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.session_secret,
    same_site="lax",
    https_only=settings.session_https_only,
    max_age=settings.session_max_age,
)
"""
secret_key  	Signs the session cookie
same_site="lax"	Restricts when browsers send the cookie cross-site
https_only	    Controls whether the cookie requires HTTPS
max_age	        Session cookie lifetime in seconds
"""

app.include_router(auth_router)
app.include_router(authorise_router)
app.include_router(consent_router)
app.include_router(token_router)
app.include_router(jwks_router)


@app.get("/health")
def health_check():
    return {
        "status":"healthy",
        "service":settings.app_name
    }