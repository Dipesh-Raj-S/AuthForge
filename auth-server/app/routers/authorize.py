from fastapi.responses import RedirectResponse
from uuid import UUID
from app.repositories.user_repo import get_by_id
from app.db.session import get_db
from sqlalchemy.orm import Session
from typing import Annotated
from fastapi import APIRouter,Query, Depends, Request
from app.schemas.authorize import AuthorizeParams
from app.services.authorize_service import validate_request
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
        return RedirectResponse(url="/login",status_code=303)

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
    return user_id

