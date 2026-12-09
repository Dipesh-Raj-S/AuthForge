"""
Why dependencies?
FastAPI dependencies are reusable functions that execute before an endpoint. 
We can attach the same CSRF check to multiple endpoints instead of repeating validation logic.
"""
from fastapi import HTTPException,Request, status
import hmac
#request:Request --> tells Python that request is expected to be a Request object.
def validate_csrf(request:Request):
    #for getting token sent by clientt
    client_token=request.headers.get("X-CSRF-Token")
    #get the expected token stored in the session
    session_token=request.session.get("csrf_token")
    #reject if either token is missing --> 
    #if not client_token--Rejects requests without a token.
    if not client_token or not session_token:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="csrf token missing"
        )
    
    #compare both tokens securely
    if hmac.compare_digest(client_token,session_token)==False:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="invalid csrf token"
        )
"""
Why don't we return True?

We don't need to. FastAPI dependencies can simply complete successfully or raise an exception.
- No exception → endpoint executes.
- HTTPException → endpoint never executes.
"""

"""
FastAPI executes validate_csrf before executing logout.
4. Important: where should we apply it?
Eventually, we'll protect all state-changing endpoints:
- POST /register
- POST /login
- POST /logout
- Later, consent, token revocation, and other relevant endpoints.
GET /csrf remains unprotected.

A state-changing endpoint is an API endpoint that modifies something on the server, rather than just retrieving information.
Think of it this way:
- Read operation: Look at something.
- Write operation: Change something.

Why do state-changing endpoints need CSRF protection?
imagine a malicious website secretly triggers:
POST /logout


Your browser might automatically attach the AuthForge session cookie.

AuthForge receives the request and sees a valid session. Without CSRF protection, it may execute the logout even though you never intended it.

With CSRF protection, the malicious website also needs the correct CSRF token in the X-CSRF-Token header,
 which it generally cannot read because of the browser's same-origin policy.
"""