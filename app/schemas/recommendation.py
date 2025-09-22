"""
Recommendation-related Pydantic schemas
"""
from pydantic import BaseModel
from typing import List, Optional
from app.schemas.product import Product

class RecommendationRequest(BaseModel):
    """Recommendation request schema"""
    user_id: Optional[int] = None
    product_id: Optional[int] = None
    limit: int = 10
    recommendation_type: str = "hybrid"  # "content", "collaborative", "hybrid"

class RecommendationItem(BaseModel):
    """Individual recommendation item"""
    product: Product
    score: float
    reason: str

class RecommendationResponse(BaseModel):
    """Recommendation response schema"""
    recommendations: List[RecommendationItem]
    recommendation_type: str
    user_id: Optional[int] = None
    product_id: Optional[int] = None

class SimilarProduct(BaseModel):
    """Similar product schema"""
    product: Product
    similarity_score: float

class SimilarProductsResponse(BaseModel):
    """Similar products response schema"""
    product_id: int
    similar_products: List[SimilarProduct]
