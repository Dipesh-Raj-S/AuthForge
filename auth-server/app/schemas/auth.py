from pydantic import BaseModel,EmailStr, Field
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str=Field(min_length=12,max_length=128)
    name : str | None=Field(default=None,min_length=1,max_length=50) # name field is optional

class LoginRequest(BaseModel):
    email:EmailStr
    password: str=Field(min_length=12,max_length=128)