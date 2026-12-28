from urllib.parse import urlencode
from app.repositories.client_repo import get_by_client_id
from app.services.consent_service import check_existing_consent
from fastapi.responses import RedirectResponse
from uuid import UUID
from app.repositories.user_repo import get_by_id
from app.db.session import get_db
from sqlalchemy.orm import Session
from typing import Annotated
from fastapi import APIRouter,Query, Depends, Request
from app.schemas.authorize import AuthorizeParams
from app.services.authorize_service import validate_request, authorisation_code_service
from app.services.exceptions import ValidateError

router=APIRouter()

#- Query() tells FastAPI to collect the parameters from the URL query string.
#- AuthorizeParams validates and groups those parameters.

@router.get("/authorize")
async def authorize(request:Request,params:Annotated[AuthorizeParams,Query()],db:Session=Depends(get_db)):
    
    client_id=params.client_id
    redirect_uri=params.redirect_uri
    response_type=params.response_type
    scope=params.scope
    state=params.state
    nonce=params.nonce
    code_challenge=params.code_challenge
    code_challenge_method=params.code_challenge_method
    
    client_from_db=validate_request(client_id,redirect_uri,response_type,scope,state,nonce,code_challenge,code_challenge_method,db)
    
    user_id=request.session.get("user_id")
    #checking whether the user is logged in
    if user_id is None:
        #raise ValidateError("kindly login or register account")
        request.session["pending_authorization"]=(request.url.path+"?"+request.url.query)#preserves the original URL, including its query parameters.
        return RedirectResponse(url="http://localhost:5174",status_code=303)

    # Converting the session string into a UUID safely
    #because we stored like this request.session["user_id"] = str(user.id)

    try:
        user_id=UUID(user_id)
    except (ValueError,TypeError):
        raise ValidateError("Invalid session userID")

    user=get_by_id(db,user_id)
    if not user:
        raise ValidateError("User not found")
    if not user.is_active:
        raise ValidateError("User not active")
    
    requested_scopes=params.scope.split()

    # Preserve the original authorization request
    request.session["pending_authorization"] = (
        request.url.path + "?" + request.url.query
    )

    # to check whether scopes were already approved in this consent flow
    granted_scopes=request.session.get("granted_scopes")
    if granted_scopes is not None:
        #ensuure granted scopes belong to this authorization request
        if not set(granted_scopes).issubset(set(requested_scopes)):
            raise ValidateError("Invalid granted scopes")

        # Ensure every requested scope has been approved
        if not set(requested_scopes).issubset(set(granted_scopes)):
            raise ValidateError("User has not approved all requested scopes")
            
        effective_scopes=granted_scopes
    else:
        #Has this particular user already approved these scopes for this particular client?
        consent_required=check_existing_consent(db,user_id,client_from_db.id,requested_scopes)
        #values came through the original URL, not the session. Session data and request URL parameters are two different things.
        #The redirect only tells the browser where to navigate. It doesn't automatically carry the previous request's parameters.
        #Then the frontend can submit the user's decision, and the backend can recover the original authorization context.
        if consent_required:
            #request.session["pending_authorization"]=(request.url.path+"?"+request.url.query)
            return RedirectResponse(url="http://localhost:5174/consent",status_code=303)
        else:
            effective_scopes = requested_scopes
        ##else part is like requested scopes are already given in permission (consent_required==False) in this case we directly go to authorziation code part..
        
    #from here consent already exists 
    #we will continue towads authorization code issueing feature
    
    auth_code=authorisation_code_service(request,client_from_db,redirect_uri,effective_scopes,code_challenge,code_challenge_method,nonce,db)
    
    params = urlencode({"code": auth_code, "state": state})
    return RedirectResponse(url=f"{redirect_uri}?{params}",status_code=303)