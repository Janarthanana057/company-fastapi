from pydantic import BaseModel,ConfigDict,Field
from pydantic import EmailStr
class EmployeeCreate(BaseModel):
    name : str = Field(min_length=3)
    company : str = Field(min_length=3)
    salary : float = Field(gt=0)
    email: str | None = None
    age: int | None = None

class EmployeeResponse(BaseModel):
    id : int
    name : str 
    company : str 
    salary : float 
    email: str | None = None
    age: int | None = None
    model_config = ConfigDict(from_attributes=True)

class UserCreate(BaseModel):
    username : str
    email : EmailStr
    password : str

class UserResponce(BaseModel):
    id : int
    username : str
    email : EmailStr
    role : str = "user"
    profile_image: str | None = None
    model_config = ConfigDict(from_attributes=True)

class UserLogin(BaseModel):
    email : EmailStr
    password : str

class Token(BaseModel):
    access_token : str
    refresh_token : str
    token_type: str

class UserRoleUpdate(BaseModel):
    role : str

class RefreshTokenRequest(BaseModel):
    refresh_token :str

class ChangePassword(BaseModel):
    old_password : str
    new_password : str

class ForgotPassword(BaseModel):
    email_id : str

class ResetPassword(BaseModel):
    reset_token : str
    new_password : str

class VerifyEmail(BaseModel):
    verification_token : str
class RegisterResponse(BaseModel):
    message: str
    verification_token: str

class UserUpdate(BaseModel):
    username : str | None = None
    email : EmailStr | None = None