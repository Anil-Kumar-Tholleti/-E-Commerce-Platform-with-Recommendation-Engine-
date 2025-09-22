"""
Admin API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from sqlalchemy import func

from app.db.session import get_db
from app.schemas.user import User
from app.schemas.product import Product, Category
from app.schemas.order import Order
from app.services.user_service import UserService
from app.services.product_service import ProductService
from app.services.order_service import OrderService
from app.core.security import get_current_admin_user
from app.db.models import OrderStatus

router = APIRouter()

@router.get("/dashboard/stats")
async def get_dashboard_stats(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Get admin dashboard statistics"""
    order_service = OrderService(db)
    product_service = ProductService(db)
    user_service = UserService(db)
    
    # Get order statistics
    order_stats = order_service.get_order_statistics()
    
    # Get product statistics
    total_products = db.query(Product).count()
    active_products = db.query(Product).filter(Product.is_active == True).count()
    low_stock_products = len(product_service.get_low_stock_products(threshold=10))
    
    # Get user statistics
    total_users = db.query(User).count()
    active_users = db.query(User).filter(User.is_active == True).count()
    admin_users = db.query(User).filter(User.role == "admin").count()
    
    # Get category statistics
    total_categories = db.query(Category).count()
    
    return {
        "orders": order_stats,
        "products": {
            "total": total_products,
            "active": active_products,
            "low_stock": low_stock_products
        },
        "users": {
            "total": total_users,
            "active": active_users,
            "admins": admin_users
        },
        "categories": {
            "total": total_categories
        }
    }

@router.get("/products/low-stock", response_model=List[Product])
async def get_low_stock_products(
    threshold: int = Query(10, ge=1, description="Stock threshold"),
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Get products with low stock"""
    product_service = ProductService(db)
    return product_service.get_low_stock_products(threshold=threshold)

@router.get("/products/top-selling")
async def get_top_selling_products(
    limit: int = Query(10, ge=1, le=50, description="Number of top products"),
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Get top selling products"""
    from app.db.models import OrderItem
    
    # Query to get top selling products
    top_products = db.query(
        Product.id,
        Product.title,
        Product.price,
        func.sum(OrderItem.quantity).label('total_sold'),
        func.sum(OrderItem.quantity * OrderItem.price).label('total_revenue')
    ).join(OrderItem, Product.id == OrderItem.product_id)\
     .join(Order, OrderItem.order_id == Order.id)\
     .filter(Order.status == OrderStatus.CONFIRMED)\
     .group_by(Product.id, Product.title, Product.price)\
     .order_by(func.sum(OrderItem.quantity).desc())\
     .limit(limit).all()
    
    return [
        {
            "product_id": product.id,
            "title": product.title,
            "price": product.price,
            "total_sold": product.total_sold,
            "total_revenue": product.total_revenue
        }
        for product in top_products
    ]

@router.get("/orders/recent", response_model=List[Order])
async def get_recent_orders(
    limit: int = Query(20, ge=1, le=100, description="Number of recent orders"),
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Get recent orders"""
    order_service = OrderService(db)
    orders, _ = order_service.get_all_orders(skip=0, limit=limit)
    return orders

@router.get("/users/inactive", response_model=List[User])
async def get_inactive_users(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Get inactive users"""
    return db.query(User).filter(User.is_active == False).all()

@router.post("/products/{product_id}/update-stock")
async def update_product_stock(
    product_id: int,
    quantity_change: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Update product stock"""
    product_service = ProductService(db)
    success = product_service.update_stock(product_id, quantity_change)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to update stock. Product not found or insufficient stock."
        )
    
    return {"message": "Stock updated successfully"}

@router.get("/analytics/sales-by-month")
async def get_sales_by_month(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Get sales analytics by month"""
    from app.db.models import Order
    from datetime import datetime, timedelta
    
    # Get sales for the last 12 months
    twelve_months_ago = datetime.utcnow() - timedelta(days=365)
    
    monthly_sales = db.query(
        func.date_trunc('month', Order.created_at).label('month'),
        func.count(Order.id).label('order_count'),
        func.sum(Order.total_amount).label('total_revenue')
    ).filter(
        Order.created_at >= twelve_months_ago,
        Order.status == OrderStatus.CONFIRMED
    ).group_by(
        func.date_trunc('month', Order.created_at)
    ).order_by('month').all()
    
    return [
        {
            "month": sale.month.strftime("%Y-%m"),
            "order_count": sale.order_count,
            "total_revenue": float(sale.total_revenue or 0)
        }
        for sale in monthly_sales
    ]

@router.get("/analytics/category-performance")
async def get_category_performance(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Get category performance analytics"""
    from app.db.models import OrderItem
    
    category_performance = db.query(
        Category.id,
        Category.name,
        func.count(OrderItem.id).label('order_count'),
        func.sum(OrderItem.quantity).label('total_quantity'),
        func.sum(OrderItem.quantity * OrderItem.price).label('total_revenue')
    ).join(Product, Category.id == Product.category_id)\
     .join(OrderItem, Product.id == OrderItem.product_id)\
     .join(Order, OrderItem.order_id == Order.id)\
     .filter(Order.status == OrderStatus.CONFIRMED)\
     .group_by(Category.id, Category.name)\
     .order_by(func.sum(OrderItem.quantity * OrderItem.price).desc())\
     .all()
    
    return [
        {
            "category_id": cat.id,
            "category_name": cat.name,
            "order_count": cat.order_count,
            "total_quantity": cat.total_quantity,
            "total_revenue": float(cat.total_revenue or 0)
        }
        for cat in category_performance
    ]
