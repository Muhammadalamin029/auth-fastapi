from pydantic import BaseModel


class CreateUser(BaseModel):

    email: str
    password: str
    username: str


class Token(BaseModel):
    access_token: str
    token_type: str
