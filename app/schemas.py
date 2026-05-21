from pydantic import BaseModel, EmailStr, conint, constr
from typing import Optional

class ProductBase(BaseModel):
    title: str
    price: float
    count: int

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    description: str

class ProductOut(ProductBase):
    id: int
    description: str

    class Config:
        from_attributes = True

class ErrorResponse(BaseModel):
    status_code: int
    message: str
    error_type: str

class User(BaseModel):
    username: str
    age: conint(gt=18)
    email: EmailStr
    password: constr(min_length=8, max_length=16)
    phone: Optional[str] = 'Unknown'

class UserResponse(BaseModel):
    username: str
    age: int
    email: str
    phone: str