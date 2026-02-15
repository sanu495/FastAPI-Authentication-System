from sqlmodel import SQLModel, Field
from typing import Optional


#--- USER TABLE ---

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_name: str = Field(unique=True)
    email: str = Field(unique=True)
    hashed_password: str

