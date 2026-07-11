import uuid
from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict


class UserCreate(BaseModel):
    """O que a API espera receber no registro."""
    email: EmailStr
    password: str
    full_name: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    """O que a API devolve. Repare: sem hashed_password."""
    id: uuid.UUID
    email: EmailStr
    full_name: str
    created_at: datetime

    # Permite o Pydantic ler diretamente de um objeto SQLAlchemy (não só de um dict)
    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"