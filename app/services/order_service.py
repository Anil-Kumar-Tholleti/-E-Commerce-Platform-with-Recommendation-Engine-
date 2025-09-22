"""
Order service for business logic
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional, Tuple
from datetime import datetime
from app.db.models import Order, OrderItem, OrderStatus, PurchaseHistory
from app.schemas.order import OrderCreate, OrderUpdate
from app.services.cart_service import CartService

class OrderService:
    """Order service class"""
    
    def __init__(self, db: Session):
        self.db = db
        self.cart_service = CartService(db)
    
    def get_order_by_id(self, order_id: int) -> Optional[Order]:
        """Get order by ID"""
        return self.db.query(Order).filter(Order.id == order_id).first()
    
    def get_user_orders(
        self, 
        user_id: int, 
        skip: int = 0, 
        limit: int = 20
    ) -> Tuple[List[Order], int]:
        """Get user orders with pagination"""
        query = self.db.query(Order).filter(Order.user_id == user_id)
        
        total = query.count()
        orders = query.order_by(Order.created_at.desc()).offset(skip).limit(limit).all()
        
        return orders, total
    
    def get_all_orders(
        self, 
        skip: int = 0, 
        limit: int = 20,
        status: Optional[OrderStatus] = None
    ) -> Tuple[List[Order], int]:
        """Get all orders with pagination and optional status filter"""
        query = self.db.query(Order)
        
        if status:
            query = query.filter(Order.status == status)
        
        total = query.count()
        orders = query.order_by(Order.created_at.desc()).offset(skip).limit(limit).all()
        
        return orders, total
    
    def create_order_from_cart(self, user_id: int, order_data: OrderCreate) -> Optional[Order]:
        """Create order from cart items"""
        # Validate cart stock
        stock_errors = self.cart_service.validate_cart_stock(user_id)
        if stock_errors:
            raise ValueError(f"Stock validation failed: {', '.join(stock_errors)}")
        
        # Get cart summary
        cart_summary = self.cart_service.get_cart_summary(user_id)
        if not cart_summary["items"]:
            raise ValueError("Cart is empty")
        
        # Create order
        db_order = Order(
            user_id=user_id,
            total_amount=cart_summary["total_amount"],
            shipping_address=order_data.shipping_address,
            payment_method=order_data.payment_method,
            status=OrderStatus.PENDING
        )
        self.db.add(db_order)
        self.db.flush()  # Get the order ID
        
        # Create order items and purchase history
        for cart_item in cart_summary["items"]:
            # Order item
            order_item = OrderItem(
                order_id=db_order.id,
                product_id=cart_item.product_id,
                quantity=cart_item.quantity,
                price=cart_item.product.price
            )
            self.db.add(order_item)
            
            # Purchase history for recommendations
            purchase_history = PurchaseHistory(
                user_id=user_id,
                product_id=cart_item.product_id,
                quantity=cart_item.quantity
            )
            self.db.add(purchase_history)
        
        # Reserve cart items (reduce stock)
        if not self.cart_service.reserve_cart_items(user_id):
            self.db.rollback()
            raise ValueError("Failed to reserve items")
        
        # Clear cart
        self.cart_service.clear_cart(user_id)
        
        self.db.commit()
        self.db.refresh(db_order)
        return db_order
    
    def update_order(self, order_id: int, order_data: OrderUpdate) -> Optional[Order]:
        """Update order information"""
        db_order = self.get_order_by_id(order_id)
        if not db_order:
            return None
        
        update_data = order_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_order, field, value)
        
        self.db.commit()
        self.db.refresh(db_order)
        return db_order
    
    def cancel_order(self, order_id: int) -> bool:
        """Cancel an order and restore stock"""
        db_order = self.get_order_by_id(order_id)
        if not db_order or db_order.status != OrderStatus.PENDING:
            return False
        
        # Restore stock
        for order_item in db_order.order_items:
            order_item.product.stock += order_item.quantity
        
        # Update order status
        db_order.status = OrderStatus.CANCELLED
        db_order.payment_status = "cancelled"
        
        self.db.commit()
        return True
    
    def confirm_order(self, order_id: int) -> bool:
        """Confirm an order"""
        db_order = self.get_order_by_id(order_id)
        if not db_order or db_order.status != OrderStatus.PENDING:
            return False
        
        db_order.status = OrderStatus.CONFIRMED
        db_order.payment_status = "confirmed"
        
        self.db.commit()
        return True
    
    def process_payment(self, order_id: int, payment_method: str) -> dict:
        """Process mock payment"""
        db_order = self.get_order_by_id(order_id)
        if not db_order:
            return {"success": False, "message": "Order not found"}
        
        if db_order.status != OrderStatus.PENDING:
            return {"success": False, "message": "Order is not in pending status"}
        
        # Mock payment processing
        import random
        payment_success = random.choice([True, True, True, False])  # 75% success rate
        
        if payment_success:
            db_order.payment_status = "paid"
            db_order.status = OrderStatus.CONFIRMED
            transaction_id = f"TXN_{random.randint(100000, 999999)}"
            self.db.commit()
            return {
                "success": True,
                "transaction_id": transaction_id,
                "message": "Payment successful"
            }
        else:
            db_order.payment_status = "failed"
            self.db.commit()
            return {
                "success": False,
                "message": "Payment failed. Please try again."
            }
    
    def get_order_statistics(self) -> dict:
        """Get order statistics for admin dashboard"""
        total_orders = self.db.query(Order).count()
        pending_orders = self.db.query(Order).filter(Order.status == OrderStatus.PENDING).count()
        confirmed_orders = self.db.query(Order).filter(Order.status == OrderStatus.CONFIRMED).count()
        cancelled_orders = self.db.query(Order).filter(Order.status == OrderStatus.CANCELLED).count()
        
        # Calculate total revenue
        from sqlalchemy import func
        total_revenue = self.db.query(func.sum(Order.total_amount)).filter(
            Order.status == OrderStatus.CONFIRMED
        ).scalar() or 0
        
        return {
            "total_orders": total_orders,
            "pending_orders": pending_orders,
            "confirmed_orders": confirmed_orders,
            "cancelled_orders": cancelled_orders,
            "total_revenue": total_revenue
        }
