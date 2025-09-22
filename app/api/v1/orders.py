"""
Order API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.db.session import get_db
from app.schemas.order import (
    Order, OrderCreate, OrderUpdate, OrderList, 
    PaymentRequest, PaymentResponse
)
from app.services.order_service import OrderService
from app.core.security import get_current_active_user, get_current_admin_user
from app.db.models import User, OrderStatus

router = APIRouter()

@router.get("/", response_model=OrderList)
async def get_user_orders(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get current user's orders"""
    order_service = OrderService(db)
    skip = (page - 1) * limit
    orders, total = order_service.get_user_orders(current_user.id, skip=skip, limit=limit)
    
    pages = (total + limit - 1) // limit
    
    return OrderList(
        orders=orders,
        total=total,
        page=page,
        limit=limit,
        pages=pages
    )

@router.get("/{order_id}", response_model=Order)
async def get_order(
    order_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get order by ID"""
    order_service = OrderService(db)
    order = order_service.get_order_by_id(order_id)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # Check if user owns the order or is admin
    if order.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    return order

@router.post("/create", response_model=Order, status_code=status.HTTP_201_CREATED)
async def create_order(
    order_data: OrderCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create order from cart"""
    order_service = OrderService(db)
    
    try:
        order = order_service.create_order_from_cart(current_user.id, order_data)
        return order
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.put("/{order_id}", response_model=Order)
async def update_order(
    order_id: int,
    order_data: OrderUpdate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Update order (admin only)"""
    order_service = OrderService(db)
    order = order_service.update_order(order_id, order_data)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    return order

@router.post("/{order_id}/cancel")
async def cancel_order(
    order_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Cancel an order"""
    order_service = OrderService(db)
    order = order_service.get_order_by_id(order_id)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # Check if user owns the order or is admin
    if order.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    success = order_service.cancel_order(order_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot cancel this order"
        )
    
    return {"message": "Order cancelled successfully"}

@router.post("/{order_id}/confirm")
async def confirm_order(
    order_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Confirm an order (admin only)"""
    order_service = OrderService(db)
    success = order_service.confirm_order(order_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot confirm this order"
        )
    
    return {"message": "Order confirmed successfully"}

@router.post("/{order_id}/payment", response_model=PaymentResponse)
async def process_payment(
    order_id: int,
    payment_data: PaymentRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Process payment for an order"""
    order_service = OrderService(db)
    order = order_service.get_order_by_id(order_id)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # Check if user owns the order
    if order.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Validate payment amount
    if payment_data.amount != order.total_amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Payment amount does not match order total"
        )
    
    result = order_service.process_payment(order_id, payment_data.payment_method)
    return PaymentResponse(**result)

# Admin endpoints
@router.get("/admin/all", response_model=OrderList)
async def get_all_orders(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    status: Optional[OrderStatus] = Query(None, description="Filter by status"),
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Get all orders (admin only)"""
    order_service = OrderService(db)
    skip = (page - 1) * limit
    orders, total = order_service.get_all_orders(skip=skip, limit=limit, status=status)
    
    pages = (total + limit - 1) // limit
    
    return OrderList(
        orders=orders,
        total=total,
        page=page,
        limit=limit,
        pages=pages
    )

@router.get("/admin/statistics")
async def get_order_statistics(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Get order statistics (admin only)"""
    order_service = OrderService(db)
    return order_service.get_order_statistics()
