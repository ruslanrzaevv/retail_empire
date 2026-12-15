from pydantic import BaseModel, Field
class Login(BaseModel):
    username: str = Field(min_length=3,max_length=32,pattern=r'^[A-Za-z0-9_]+$')
    password: str = Field(min_length=8,max_length=128)
class Register(Login):
    display_name: str = Field(min_length=1,max_length=80)
class ProfileUpdate(BaseModel):
    display_name: str = Field(min_length=1,max_length=80)
