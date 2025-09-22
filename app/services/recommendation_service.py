"""
Recommendation service for business logic
"""
from sqlalchemy.orm import Session
from typing import List, Optional, Tuple
import os
import pickle
import numpy as np

from app.core.config import settings
from ml.utils import RecommendationEngine

class RecommendationService:
    """Recommendation service class"""
    
    def __init__(self, db: Session):
        self.db = db
        self.model = None
        self.model_path = os.path.join(settings.ML_MODEL_PATH, "recommendation_model.pkl")
        self._load_model()
    
    def _load_model(self):
        """Load the recommendation model"""
        try:
            if os.path.exists(self.model_path):
                self.model = RecommendationEngine()
                self.model.load_model(self.model_path)
            else:
                print("Recommendation model not found. Please train the model first.")
        except Exception as e:
            print(f"Error loading recommendation model: {e}")
            self.model = None
    
    def get_product_recommendations(
        self, 
        product_id: int, 
        limit: int = 10
    ) -> List[Tuple[int, float]]:
        """Get content-based recommendations for a product"""
        if not self.model:
            return []
        
        try:
            recommendations = self.model.content_based_recommendations(product_id, limit)
            return recommendations
        except Exception as e:
            print(f"Error getting product recommendations: {e}")
            return []
    
    def get_user_recommendations(
        self, 
        user_id: int, 
        limit: int = 10
    ) -> List[Tuple[int, float]]:
        """Get collaborative filtering recommendations for a user"""
        if not self.model:
            return []
        
        try:
            recommendations = self.model.collaborative_recommendations(user_id, limit)
            return recommendations
        except Exception as e:
            print(f"Error getting user recommendations: {e}")
            return []
    
    def get_hybrid_recommendations(
        self, 
        user_id: Optional[int] = None, 
        product_id: Optional[int] = None, 
        limit: int = 10
    ) -> List[Tuple[int, float]]:
        """Get hybrid recommendations"""
        if not self.model:
            return []
        
        try:
            recommendations = self.model.hybrid_recommendations(user_id, product_id, limit)
            return recommendations
        except Exception as e:
            print(f"Error getting hybrid recommendations: {e}")
            return []
    
    def get_similar_products(
        self, 
        product_id: int, 
        limit: int = 10
    ) -> List[Tuple[int, float]]:
        """Get similar products using content-based filtering"""
        return self.get_product_recommendations(product_id, limit)
    
    def get_personalized_recommendations(
        self, 
        user_id: int, 
        limit: int = 10
    ) -> List[Tuple[int, float]]:
        """Get personalized recommendations for a user"""
        return self.get_hybrid_recommendations(user_id=user_id, limit=limit)
    
    def get_recommendation_reasons(self, product_id: int, recommended_product_id: int) -> str:
        """Get reason for recommendation"""
        # This is a simplified version - in practice, you'd want more sophisticated reasoning
        from app.services.product_service import ProductService
        product_service = ProductService(self.db)
        
        product = product_service.get_product_by_id(product_id)
        recommended_product = product_service.get_product_by_id(recommended_product_id)
        
        if not product or not recommended_product:
            return "Similar product"
        
        # Check for common tags
        if product.tags and recommended_product.tags:
            product_tags = set(product.tags.lower().split(','))
            recommended_tags = set(recommended_product.tags.lower().split(','))
            common_tags = product_tags.intersection(recommended_tags)
            
            if common_tags:
                return f"Similar tags: {', '.join(common_tags)}"
        
        # Check for same category
        if product.category_id == recommended_product.category_id:
            return "Same category"
        
        return "Similar product"
    
    def refresh_model(self):
        """Refresh the recommendation model"""
        self._load_model()
    
    def is_model_available(self) -> bool:
        """Check if the recommendation model is available"""
        return self.model is not None
