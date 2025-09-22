"""
Cart service for business logic
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional
from app.db.models import CartItem, Product
from app.schemas.cart import CartItemCreate, CartItemUpdate

class CartService:
    """Cart service class"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_cart_items(self, user_id: int) -> List[CartItem]:
        """Get all cart items for a user"""
        return self.db.query(CartItem).filter(CartItem.user_id == user_id).all()
    
    def get_cart_item(self, user_id: int, product_id: int) -> Optional[CartItem]:
        """Get specific cart item"""
        return self.db.query(CartItem).filter(
            and_(CartItem.user_id == user_id, CartItem.product_id == product_id)
        ).first()
    
    def add_to_cart(self, user_id: int, cart_item_data: CartItemCreate) -> CartItem:
        """Add item to cart or update quantity if exists"""
        existing_item = self.get_cart_item(user_id, cart_item_data.product_id)
        
        if existing_item:
            # Update quantity
            existing_item.quantity += cart_item_data.quantity
            self.db.commit()
            self.db.refresh(existing_item)
            return existing_item
        else:
            # Create new cart item
            db_cart_item = CartItem(
                user_id=user_id,
                product_id=cart_item_data.product_id,
                quantity=cart_item_data.quantity
            )
            self.db.add(db_cart_item)
            self.db.commit()
            self.db.refresh(db_cart_item)
            return db_cart_item
    
    def update_cart_item(self, user_id: int, product_id: int, cart_item_data: CartItemUpdate) -> Optional[CartItem]:
        """Update cart item quantity"""
        cart_item = self.get_cart_item(user_id, product_id)
        if not cart_item:
            return None
        
        cart_item.quantity = cart_item_data.quantity
        self.db.commit()
        self.db.refresh(cart_item)
        return cart_item
    
    def remove_from_cart(self, user_id: int, product_id: int) -> bool:
        """Remove item from cart"""
        cart_item = self.get_cart_item(user_id, product_id)
        if not cart_item:
            return False
        
        self.db.delete(cart_item)
        self.db.commit()
        return True
    
    def clear_cart(self, user_id: int) -> bool:
        """Clear all items from cart"""
        cart_items = self.get_cart_items(user_id)
        for item in cart_items:
            self.db.delete(item)
        self.db.commit()
        return True
    
    def get_cart_summary(self, user_id: int) -> dict:
        """Get cart summary with total amount"""
        cart_items = self.get_cart_items(user_id)
        
        total_items = sum(item.quantity for item in cart_items)
        total_amount = sum(item.quantity * item.product.price for item in cart_items)
        
        return {
            "items": cart_items,
            "total_items": total_items,
            "total_amount": total_amount
        }
    
    def validate_cart_stock(self, user_id: int) -> List[str]:
        """Validate cart items have sufficient stock"""
        cart_items = self.get_cart_items(user_id)
        errors = []
        
        for item in cart_items:
            if item.quantity > item.product.stock:
                errors.append(f"Insufficient stock for {item.product.title}. Available: {item.product.stock}, Requested: {item.quantity}")
        
        return errors
    
    def reserve_cart_items(self, user_id: int) -> bool:
        """Reserve cart items (reduce stock)"""
        cart_items = self.get_cart_items(user_id)
        
        # Check stock availability first
        for item in cart_items:
            if item.quantity > item.product.stock:
                return False
        
        # Reserve items
        for item in cart_items:
            item.product.stock -= item.quantity
        
        self.db.commit()
        return True
