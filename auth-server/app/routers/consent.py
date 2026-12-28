from app.services.exceptions import ValidateError
from app.security.validation import is_redirect_uri_registered
from app.repositories.user_consent_repo import get_user_consent, update_consent, create_consent, client_redirect_uri
from fastapi.responses import RedirectResponse
from uuid import UUID
from app.repositories.user_repo import get_by_id
from app.services.consent_service import check_existing_consent, get_new_scopes
from urllib.parse import urlparse, parse_qs, urlencode
from app.db.session import get_db
from sqlalchemy.orm import Session
from fastapi import APIRouter, Request, Depends, HTTPException
from app.repositories.client_repo import get_by_client_id

from app.schemas.consent import ConsentRequest


router=APIRouter()

@router.get("/consent/details")
#You don't need params here.onsent page is accessed through: http://localhost:5174/consent
#The original OAuth parameters are already stored in the session. They aren't being sent as query parameters to this endpoint.
async def request_scope(request:Request,db:Session=Depends(get_db)):
    ## 1. Retrieve the pending authorization URL from the session
    pending_auth=request.session.get("pending_authorization")
    #/authorize?client_id=demo-client&scope=openid%20profile%20email
    if not pending_auth:
        raise HTTPException(
            status_code=400,
            detail="No pending authorization request"
        )

    #extract query string from the saved URL
    query_string=urlparse(pending_auth).query
    params=parse_qs(query_string)
    #now after parsing, params look like
    """
    {
        "client_id": ["demo-client"],
        "scope": ["openid profile email"]
    }
    """
    requested_scope=params.get("scope",[None])[0] #returns a list, not a plain string.
    client_id=params.get("client_id",[None])[0]

    if not client_id or not requested_scope.split():
        raise HTTPException(
            status_code=400,
            detail="Invalid pending authorization request"
        )

    client = get_by_client_id(db, client_id)
    
    if not client:
        raise HTTPException(
            status_code=404,
            detail="Client not found"
        )

    if not client.is_active:
        raise HTTPException(
            status_code=400,
            detail="Client is inactive"
        )
    
    user_id = request.session.get("user_id")

    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="User not authenticated"
        )

    user_id = UUID(user_id)
    requested_scopes = requested_scope.split()

    if check_existing_consent(db, user_id, client.id, requested_scopes):
        scopes_to_display = get_new_scopes(db, user_id, client.id, requested_scopes)
    else:
        scopes_to_display = []
    request.session["pending_consent_scopes"]=scopes_to_display
    return {
        "client_name": client.client_name,
        "scopes": scopes_to_display
    }

    
@router.post("/consent/allow")
async def user_consent_choice(data: ConsentRequest,request: Request,db: Session = Depends(get_db)):
    # Retrieve pending session information
    pending_auth = request.session.get("pending_authorization")
    pending_scopes = request.session.get("pending_consent_scopes")
    session_user_id = request.session.get("user_id")

    if not pending_auth or pending_scopes is None or not session_user_id:
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired consent request"
        )

    #. Validate user
    try:
        user_id = UUID(session_user_id)
    except (ValueError, TypeError):
        raise HTTPException(status_code=401, detail="Invalid user session")

    user = get_by_id(db, user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="User not found or inactive")

    # Recovering original authorization request
    params = parse_qs(urlparse(pending_auth).query)

    external_client_id = params.get("client_id", [None])[0]
    original_scopes = params.get("scope", [None])[0]
    state = params.get("state", [None])[0]

    if not external_client_id or not original_scopes:
        raise HTTPException(status_code=400, detail="Invalid authorization request")

    client = get_by_client_id(db, external_client_id)

    if not client or not client.is_active:
        raise HTTPException(status_code=400, detail="Invalid client")

    # 4. Validate submitted scopes
    approved_scopes=data.approved_scopes

    if len(approved_scopes) != len(set(approved_scopes)):
        raise HTTPException(status_code=400, detail="Duplicate approved scopes")

    if not set(approved_scopes).issubset(set(pending_scopes)):
        raise HTTPException(status_code=400, detail="Invalid approved scopes")

    

    #  Save approved scopes
    existing_consent = get_user_consent(db, user_id, client.id)
    existing_scopes = existing_consent.scopes if existing_consent else []
    granted_scopes = list(dict.fromkeys(existing_scopes + approved_scopes))
    
    # OIDC requires the openid scope to continue this request
    if "openid" not in granted_scopes:
        raise HTTPException(
            status_code=400,
            detail="The openid scope is required"
        )
    if not set(original_scopes.split()).issubset(set(granted_scopes)):
        raise ValidateError("incomplete consent. Client requires approval of all the requested scopes")
    request.session["granted_scopes"] = granted_scopes
    try:
        if existing_consent:
            update_consent(db, user_id, client.id, approved_scopes)
        else:
            create_consent(db, user_id, client.id, approved_scopes)

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to save consent"
        )
    """
    #Initially, params["scope"] contained all the scopes requested by the client, extracted from the original authorization URL.
    #  Update the original authorization URL to contain only the scopes approved by the user.
    params["scope"] = [" ".join(approved_scopes)]

    #Convert the dictionary back into a query string
    updated_query = urlencode([(key, value) for key, values in params.items() for value in values])
    
    iterates through every key and its list of values.
    For our example, the list comprehension produces:
    [    ("client_id", "demo-client"),    ("scope", "openid profile")]
    Then urlencode() converts these key-value pairs into a URL-encoded query string:
    client_id=demo-client&scope=openid+profile
    
    pending_auth = urlparse(pending_auth)._replace(query=updated_query).geturl()
    """
    # 7. Clear pending consent information
    request.session.pop("pending_consent_scopes", None)

    # Keep pending_authorization until authorization completes.
    #request.session["pending_authorization"] = pending_auth

    return RedirectResponse(url=pending_auth, status_code=303)
    

@router.post("/consent/deny")
async def user_consent_deny(request: Request,db: Session = Depends(get_db)):
    pending_auth = request.session.get("pending_authorization")

    if not pending_auth:
        raise HTTPException(
            status_code=400,
            detail="No pending authorization request"
        )

    params = parse_qs(urlparse(pending_auth).query)

    external_client_id = params.get("client_id", [None])[0]
    state = params.get("state", [None])[0]
    redirect_uri = params.get("redirect_uri", [None])[0]

    if not external_client_id or not redirect_uri:
        raise HTTPException(
            status_code=400,
            detail="Invalid authorization request"
        )

    client = get_by_client_id(db, external_client_id)

    if not client or not client.is_active:
        raise HTTPException(
            status_code=400,
            detail="Invalid client"
        )

    # Verify the redirect URI against registered client URIs
    if not is_redirect_uri_registered(client, redirect_uri):
        raise HTTPException(
            status_code=400,
            detail="Invalid redirect URI"
        )

    # Construct OAuth error response
    error_params = {
        "error": "access_denied"
    }

    if state:
        error_params["state"] = state

    error_url = redirect_uri + "?" + urlencode(error_params)

    # Clear pending authorization information
    request.session.pop("pending_authorization", None)
    request.session.pop("pending_consent_scopes", None)

    return RedirectResponse(url=error_url, status_code=303)

    """
    The client originally sent:
    state=abc123
    When AuthForge redirects back, it should return the same state value.
    This allows the client to associate the response with its original authorization request and helps protect against CSRF.
    """