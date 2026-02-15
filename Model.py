from pydantic import BaseModel


# User create

class UserCreate(BaseModel):
    user_name:str
    email:str
    password:str

class UserResponse(BaseModel):
    user_name:str
    email:str

class Token(BaseModel):
    access_token:str
    token_type:str

class ForgotPasswordRequest(BaseModel):
    email: str

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str
    confirm_password: str