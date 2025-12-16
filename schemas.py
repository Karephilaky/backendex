from pydantic import BaseModel

class UserCreate(BaseModel):
    username: str
    password: str
    role: str

class ItemCreate(BaseModel):
    name: str
    description: str | None = None
    price_cents: int
    stock: int

class OrderCreate(BaseModel):
    item_id: int
    quantity: int
    customer_name: str
    address: str
    phone: str
