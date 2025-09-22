"""
Product API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.db.session import get_db
from app.schemas.product import (
    Product, ProductCreate, ProductUpdate, ProductSearch, 
    ProductList, Category, CategoryCreate
)
from app.services.product_service import ProductService
from app.core.security import get_current_active_user, get_current_admin_user
from app.db.models import User

router = APIRouter()

@router.get("/", response_model=ProductList)
async def get_products(
    query: Optional[str] = Query(None, description="Search query"),
    category_id: Optional[int] = Query(None, description="Category ID filter"),
    min_price: Optional[str] = Query(None, description="Minimum price"),
    max_price: Optional[str] = Query(None, description="Maximum price"),
    tags: Optional[str] = Query(None, description="Comma-separated tags"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db)
):
    """Get products with search and pagination"""
    product_service = ProductService(db)
    
    # Convert string price parameters to float, handling empty strings
    min_price_float = None
    max_price_float = None
    
    if min_price and min_price.strip():
        try:
            min_price_float = float(min_price)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid min_price value"
            )
    
    if max_price and max_price.strip():
        try:
            max_price_float = float(max_price)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid max_price value"
            )
    
    search_params = ProductSearch(
        query=query,
        category_id=category_id,
        min_price=min_price_float,
        max_price=max_price_float,
        tags=tags,
        page=page,
        limit=limit
    )
    
    skip = (page - 1) * limit
    products, total = product_service.get_products(skip=skip, limit=limit, search_params=search_params)
    
    pages = (total + limit - 1) // limit
    
    return ProductList(
        products=products,
        total=total,
        page=page,
        limit=limit,
        pages=pages
    )

@router.get("/{product_id}", response_model=Product)
async def get_product(product_id: int, db: Session = Depends(get_db)):
    """Get product by ID"""
    product_service = ProductService(db)
    product = product_service.get_product_by_id(product_id)
    
    if not product or not product.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    return product

@router.post("/", response_model=Product, status_code=status.HTTP_201_CREATED)
async def create_product(
    product_data: ProductCreate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Create a new product (admin only)"""
    product_service = ProductService(db)
    product = product_service.create_product(product_data)
    return product

@router.put("/{product_id}", response_model=Product)
async def update_product(
    product_id: int,
    product_data: ProductUpdate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Update product (admin only)"""
    product_service = ProductService(db)
    product = product_service.update_product(product_id, product_data)
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    return product

@router.delete("/{product_id}")
async def delete_product(
    product_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Delete product (admin only)"""
    product_service = ProductService(db)
    success = product_service.delete_product(product_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    return {"message": "Product deleted successfully"}

@router.get("/featured/list", response_model=list[Product])
async def get_featured_products(
    limit: int = Query(10, ge=1, le=50, description="Number of featured products"),
    db: Session = Depends(get_db)
):
    """Get featured products"""
    product_service = ProductService(db)
    return product_service.get_featured_products(limit=limit)

@router.get("/category/{category_id}", response_model=ProductList)
async def get_products_by_category(
    category_id: int,
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db)
):
    """Get products by category"""
    product_service = ProductService(db)
    
    skip = (page - 1) * limit
    products, total = product_service.get_products_by_category(category_id, skip=skip, limit=limit)
    
    pages = (total + limit - 1) // limit
    
    return ProductList(
        products=products,
        total=total,
        page=page,
        limit=limit,
        pages=pages
    )

# Category endpoints
@router.get("/categories/list", response_model=list[Category])
async def get_categories(db: Session = Depends(get_db)):
    """Get all categories"""
    product_service = ProductService(db)
    return product_service.get_categories()

@router.post("/categories/", response_model=Category, status_code=status.HTTP_201_CREATED)
async def create_category(
    category_data: CategoryCreate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Create a new category (admin only)"""
    product_service = ProductService(db)
    category = product_service.create_category(category_data.name, category_data.description)
    return category
