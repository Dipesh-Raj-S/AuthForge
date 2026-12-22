from pydantic import BaseModel

class ConsentRequest(BaseModel):
    approved_scopes:list[str]