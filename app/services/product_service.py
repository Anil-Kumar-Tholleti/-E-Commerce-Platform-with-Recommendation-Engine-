"""
Product service for business logic
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from typing import List, Optional, Tuple
from app.db.models import Product, Category
from app.schemas.product import ProductCreate, ProductUpdate, ProductSearch

class ProductService:
    """Product service class"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_product_by_id(self, product_id: int) -> Optional[Product]:
        """Get product by ID"""
        return self.db.query(Product).filter(Product.id == product_id).first()
    
    def get_products(
        self, 
        skip: int = 0, 
        limit: int = 20, 
        search_params: Optional[ProductSearch] = None
    ) -> Tuple[List[Product], int]:
        """Get products with optional search and pagination"""
        query = self.db.query(Product).filter(Product.is_active == True)
        
        if search_params:
            # Text search
            if search_params.query:
                search_term = f"%{search_params.query}%"
                query = query.filter(
                    or_(
                        Product.title.ilike(search_term),
                        Product.description.ilike(search_term),
                        Product.tags.ilike(search_term)
                    )
                )
            
            # Category filter
            if search_params.category_id:
                query = query.filter(Product.category_id == search_params.category_id)
            
            # Price range filter
            if search_params.min_price is not None:
                query = query.filter(Product.price >= search_params.min_price)
            if search_params.max_price is not None:
                query = query.filter(Product.price <= search_params.max_price)
            
            # Tags filter
            if search_params.tags:
                tag_terms = [tag.strip() for tag in search_params.tags.split(",")]
                for tag in tag_terms:
                    query = query.filter(Product.tags.ilike(f"%{tag}%"))
        
        # Get total count
        total = query.count()
        
        # Apply pagination
        products = query.offset(skip).limit(limit).all()
        
        return products, total
    
    def create_product(self, product_data: ProductCreate) -> Product:
        """Create a new product"""
        db_product = Product(**product_data.dict())
        self.db.add(db_product)
        self.db.commit()
        self.db.refresh(db_product)
        return db_product
    
    def update_product(self, product_id: int, product_data: ProductUpdate) -> Optional[Product]:
        """Update product information"""
        db_product = self.get_product_by_id(product_id)
        if not db_product:
            return None
        
        update_data = product_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_product, field, value)
        
        self.db.commit()
        self.db.refresh(db_product)
        return db_product
    
    def delete_product(self, product_id: int) -> bool:
        """Delete a product (soft delete by setting is_active=False)"""
        db_product = self.get_product_by_id(product_id)
        if not db_product:
            return False
        
        db_product.is_active = False
        self.db.commit()
        return True
    
    def update_stock(self, product_id: int, quantity_change: int) -> bool:
        """Update product stock"""
        db_product = self.get_product_by_id(product_id)
        if not db_product:
            return False
        
        new_stock = db_product.stock + quantity_change
        if new_stock < 0:
            return False  # Insufficient stock
        
        db_product.stock = new_stock
        self.db.commit()
        return True
    
    def get_categories(self) -> List[Category]:
        """Get all categories"""
        return self.db.query(Category).all()
    
    def create_category(self, name: str, description: Optional[str] = None) -> Category:
        """Create a new category"""
        db_category = Category(name=name, description=description)
        self.db.add(db_category)
        self.db.commit()
        self.db.refresh(db_category)
        return db_category
    
    def get_products_by_category(self, category_id: int, skip: int = 0, limit: int = 20) -> Tuple[List[Product], int]:
        """Get products by category"""
        query = self.db.query(Product).filter(
            and_(Product.category_id == category_id, Product.is_active == True)
        )
        
        total = query.count()
        products = query.offset(skip).limit(limit).all()
        
        return products, total
    
    def get_featured_products(self, limit: int = 10) -> List[Product]:
        """Get featured products (most recent)"""
        return self.db.query(Product).filter(Product.is_active == True).order_by(Product.created_at.desc()).limit(limit).all()
    
    def get_low_stock_products(self, threshold: int = 10) -> List[Product]:
        """Get products with low stock"""
        return self.db.query(Product).filter(
            and_(Product.stock <= threshold, Product.is_active == True)
        ).all()
