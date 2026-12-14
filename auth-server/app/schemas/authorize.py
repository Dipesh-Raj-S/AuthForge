from pydantic import BaseModel

class AuthorizeParams(BaseModel):
    client_id: str | None =None
    redirect_uri: str | None=None
    response_type:str | None=None
    scope:str | None=None
    state:str | None=None
    nonce: str | None=None
    code_challenge: str | None=None
    code_challenge_method:str | None=None
    