"""
Cart API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.cart import CartItem, CartItemCreate, CartItemUpdate, CartSummary
from app.services.cart_service import CartService
from app.core.security import get_current_active_user
from app.db.models import User

router = APIRouter()

@router.get("/", response_model=CartSummary)
async def get_cart(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get user's cart"""
    cart_service = CartService(db)
    cart_summary = cart_service.get_cart_summary(current_user.id)
    return CartSummary(**cart_summary)

@router.post("/add", response_model=CartItem, status_code=status.HTTP_201_CREATED)
async def add_to_cart(
    cart_item_data: CartItemCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Add item to cart"""
    cart_service = CartService(db)
    
    # Check if product exists and has stock
    from app.services.product_service import ProductService
    product_service = ProductService(db)
    product = product_service.get_product_by_id(cart_item_data.product_id)
    
    if not product or not product.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    if product.stock < cart_item_data.quantity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Insufficient stock. Available: {product.stock}"
        )
    
    cart_item = cart_service.add_to_cart(current_user.id, cart_item_data)
    return cart_item

@router.put("/update/{product_id}", response_model=CartItem)
async def update_cart_item(
    product_id: int,
    cart_item_data: CartItemUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update cart item quantity"""
    cart_service = CartService(db)
    
    # Check if product exists and has stock
    from app.services.product_service import ProductService
    product_service = ProductService(db)
    product = product_service.get_product_by_id(product_id)
    
    if not product or not product.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    if product.stock < cart_item_data.quantity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Insufficient stock. Available: {product.stock}"
        )
    
    cart_item = cart_service.update_cart_item(current_user.id, product_id, cart_item_data)
    
    if not cart_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found in cart"
        )
    
    return cart_item

@router.delete("/remove/{product_id}")
async def remove_from_cart(
    product_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Remove item from cart"""
    cart_service = CartService(db)
    success = cart_service.remove_from_cart(current_user.id, product_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found in cart"
        )
    
    return {"message": "Item removed from cart"}

@router.delete("/clear")
async def clear_cart(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Clear all items from cart"""
    cart_service = CartService(db)
    cart_service.clear_cart(current_user.id)
    return {"message": "Cart cleared"}

@router.get("/validate")
async def validate_cart(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Validate cart items for stock availability"""
    cart_service = CartService(db)
    errors = cart_service.validate_cart_stock(current_user.id)
    
    return {
        "valid": len(errors) == 0,
        "errors": errors
    }
