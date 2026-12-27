from pydantic import BaseModel
from typing import Optional, List

class UserSchema(BaseModel):
    name: str
    email: str
    password: str
    active: Optional[bool]
    admin: Optional[bool]

    class Config:
        from_attributes = True

class OrderSchema(BaseModel):
    user: int

    class Config:
        from_attributes = True

class LoginSchema(BaseModel):
    email: str
    password: str

    class Config:
        from_attributes = True

class ItemSchema(BaseModel):
    quantity = int
    product = str
    price = float

    class Config:
        from_attributes = True

class OrderResponseSchema(BaseModel):
    id: int
    status: str
    amount: float
    items: List[ItemSchema]

    class Config:
        from_attributes = True