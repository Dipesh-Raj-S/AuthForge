from fastapi import FastAPI
from app.config import settings
from starlette.middleware.sessions import SessionMiddleware
from app.routers.auth import router as auth_router
from app.routers.authorize import router as authorise_router


from fastapi import Request
from fastapi.responses import JSONResponse
from app.services.exceptions import OAuthError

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



app.add_middleware(
    SessionMiddleware,
    secret_key=settings.session_secret,
    same_site="lax",
    https_only=settings.session_https_only,
    max_age=settings.session_max_age,
)
app.include_router(auth_router)
app.include_router(authorise_router)

@app.get("/health")
def health_check():
    return {
        "status":"healthy",
        "service":settings.app_name
    }