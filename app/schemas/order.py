"""
Order-related Pydantic schemas
"""
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from app.db.models import OrderStatus
from app.schemas.product import Product

class OrderItemBase(BaseModel):
    """Base order item schema"""
    product_id: int
    quantity: int
    price: float

class OrderItem(OrderItemBase):
    """Order item response schema"""
    id: int
    product: Product
    
    class Config:
        from_attributes = True

class OrderBase(BaseModel):
    """Base order schema"""
    shipping_address: Optional[str] = None
    payment_method: Optional[str] = None

class OrderCreate(OrderBase):
    """Order creation schema"""
    pass

class OrderUpdate(BaseModel):
    """Order update schema"""
    status: Optional[OrderStatus] = None
    shipping_address: Optional[str] = None
    payment_method: Optional[str] = None
    payment_status: Optional[str] = None

class Order(OrderBase):
    """Order response schema"""
    id: int
    user_id: int
    total_amount: float
    status: OrderStatus
    payment_status: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    order_items: List[OrderItem] = []
    
    class Config:
        from_attributes = True

class OrderList(BaseModel):
    """Order list response"""
    orders: List[Order]
    total: int
    page: int
    limit: int
    pages: int

class PaymentRequest(BaseModel):
    """Payment request schema"""
    order_id: int
    payment_method: str
    amount: float

class PaymentResponse(BaseModel):
    """Payment response schema"""
    success: bool
    transaction_id: Optional[str] = None
    message: str
