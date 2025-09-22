"""
Product-related Pydantic schemas
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class CategoryBase(BaseModel):
    """Base category schema"""
    name: str
    description: Optional[str] = None

class CategoryCreate(CategoryBase):
    """Category creation schema"""
    pass

class Category(CategoryBase):
    """Category response schema"""
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class ProductBase(BaseModel):
    """Base product schema"""
    title: str
    description: Optional[str] = None
    price: float
    stock: int = 0
    image_url: Optional[str] = None
    tags: Optional[str] = None
    category_id: Optional[int] = None

class ProductCreate(ProductBase):
    """Product creation schema"""
    pass

class ProductUpdate(BaseModel):
    """Product update schema"""
    title: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    stock: Optional[int] = None
    image_url: Optional[str] = None
    tags: Optional[str] = None
    category_id: Optional[int] = None
    is_active: Optional[bool] = None

class Product(ProductBase):
    """Product response schema"""
    id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    category: Optional[Category] = None
    
    class Config:
        from_attributes = True

class ProductSearch(BaseModel):
    """Product search parameters"""
    query: Optional[str] = None
    category_id: Optional[int] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    tags: Optional[str] = None
    page: int = 1
    limit: int = 20

class ProductList(BaseModel):
    """Paginated product list response"""
    products: List[Product]
    total: int
    page: int
    limit: int
    pages: int
