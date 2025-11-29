from typing import Optional
from datetime import datetime, date, time
from pydantic import BaseModel
from uuid import UUID


# User models
class UserBase(BaseModel):
    username: str
    email: str
    role: str
    first_name: str
    last_name: str


class UserCreate(UserBase):
    password_hash: str


class User(UserBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Customer models
class CustomerBase(BaseModel):
    first_name: str
    last_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None


class CustomerCreate(CustomerBase):
    pass


class Customer(CustomerBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Menu models
class MenuItemBase(BaseModel):
    name: str
    description: Optional[str] = None
    category_id: UUID
    price: float
    cost: Optional[float] = None
    is_available: bool = True
    preparation_time: Optional[int] = None


class MenuItemCreate(MenuItemBase):
    pass


class MenuItem(MenuItemBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Order models
class OrderItemCreate(BaseModel):
    menu_item_id: UUID
    quantity: int
    special_instructions: Optional[str] = None


class OrderCreate(BaseModel):
    customer_id: Optional[UUID] = None
    table_id: UUID
    waiter_id: Optional[UUID] = None
    order_items: list[OrderItemCreate]
    notes: Optional[str] = None


class Order(BaseModel):
    id: UUID
    order_number: str
    customer_id: Optional[UUID]
    table_id: UUID
    waiter_id: Optional[UUID]
    status: str
    total_amount: float
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Inventory models
class InventoryUpdate(BaseModel):
    ingredient_id: UUID
    quantity_change: float
    unit_cost: Optional[float] = None
    supplier_id: Optional[UUID] = None


class Inventory(BaseModel):
    id: UUID
    ingredient_id: UUID
    quantity: float
    unit_cost: Optional[float] = None

    class Config:
        from_attributes = True


# Table models
class Table(BaseModel):
    id: UUID
    table_number: str
    capacity: int
    location: Optional[str] = None
    status: str

    class Config:
        from_attributes = True

