"""
Cart-related Pydantic schemas
"""
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from app.schemas.product import Product

class CartItemBase(BaseModel):
    """Base cart item schema"""
    product_id: int
    quantity: int

class CartItemCreate(CartItemBase):
    """Cart item creation schema"""
    pass

class CartItemUpdate(BaseModel):
    """Cart item update schema"""
    quantity: int

class CartItem(CartItemBase):
    """Cart item response schema"""
    id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    product: Product
    
    class Config:
        from_attributes = True

class CartSummary(BaseModel):
    """Cart summary schema"""
    items: List[CartItem]
    total_items: int
    total_amount: float
