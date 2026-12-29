from fastapi import Form
from pydantic import BaseModel

class TokenRequet(BaseModel):
    grant_type: str=Form(default="authorization_code")
    code: str=Form(min_length=43,max_length=43)
    redirect_uri:str
    client_id :str
    code_verifier:str
    