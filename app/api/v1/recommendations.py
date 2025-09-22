"""
Recommendation API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from app.db.session import get_db
from app.schemas.recommendation import (
    RecommendationResponse, RecommendationItem, 
    SimilarProductsResponse, SimilarProduct
)
from app.services.recommendation_service import RecommendationService
from app.services.product_service import ProductService
from app.core.security import get_current_active_user
from app.db.models import User

router = APIRouter()

@router.get("/product/{product_id}", response_model=SimilarProductsResponse)
async def get_similar_products(
    product_id: int,
    limit: int = Query(10, ge=1, le=50, description="Number of similar products"),
    db: Session = Depends(get_db)
):
    """Get similar products based on content"""
    recommendation_service = RecommendationService(db)
    product_service = ProductService(db)
    
    # Check if product exists
    product = product_service.get_product_by_id(product_id)
    if not product or not product.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Get recommendations
    recommendations = recommendation_service.get_similar_products(product_id, limit)
    
    # Get product details
    similar_products = []
    for rec_product_id, score in recommendations:
        rec_product = product_service.get_product_by_id(rec_product_id)
        if rec_product and rec_product.is_active:
            similar_products.append(SimilarProduct(
                product=rec_product,
                similarity_score=float(score)
            ))
    
    return SimilarProductsResponse(
        product_id=product_id,
        similar_products=similar_products
    )

@router.get("/user/{user_id}", response_model=RecommendationResponse)
async def get_user_recommendations(
    user_id: int,
    limit: int = Query(10, ge=1, le=50, description="Number of recommendations"),
    recommendation_type: str = Query("hybrid", description="Type of recommendation"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get personalized recommendations for a user"""
    # Check if user can access recommendations for this user
    if current_user.id != user_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    recommendation_service = RecommendationService(db)
    product_service = ProductService(db)
    
    # Check if model is available
    if not recommendation_service.is_model_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Recommendation service is not available. Please train the model first."
        )
    
    # Get recommendations based on type
    if recommendation_type == "content":
        recommendations = recommendation_service.get_product_recommendations(user_id, limit)
    elif recommendation_type == "collaborative":
        recommendations = recommendation_service.get_user_recommendations(user_id, limit)
    elif recommendation_type == "hybrid":
        recommendations = recommendation_service.get_hybrid_recommendations(user_id=user_id, limit=limit)
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid recommendation type. Must be 'content', 'collaborative', or 'hybrid'"
        )
    
    # Get product details and reasons
    recommendation_items = []
    for rec_product_id, score in recommendations:
        rec_product = product_service.get_product_by_id(rec_product_id)
        if rec_product and rec_product.is_active:
            reason = recommendation_service.get_recommendation_reasons(user_id, rec_product_id)
            recommendation_items.append(RecommendationItem(
                product=rec_product,
                score=float(score),
                reason=reason
            ))
    
    return RecommendationResponse(
        recommendations=recommendation_items,
        recommendation_type=recommendation_type,
        user_id=user_id
    )

@router.get("/me", response_model=RecommendationResponse)
async def get_my_recommendations(
    limit: int = Query(10, ge=1, le=50, description="Number of recommendations"),
    recommendation_type: str = Query("hybrid", description="Type of recommendation"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get personalized recommendations for current user"""
    return await get_user_recommendations(
        user_id=current_user.id,
        limit=limit,
        recommendation_type=recommendation_type,
        current_user=current_user,
        db=db
    )

@router.get("/product/{product_id}/hybrid", response_model=RecommendationResponse)
async def get_hybrid_recommendations_for_product(
    product_id: int,
    user_id: Optional[int] = Query(None, description="User ID for personalization"),
    limit: int = Query(10, ge=1, le=50, description="Number of recommendations"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get hybrid recommendations for a product"""
    recommendation_service = RecommendationService(db)
    product_service = ProductService(db)
    
    # Check if product exists
    product = product_service.get_product_by_id(product_id)
    if not product or not product.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Check if model is available
    if not recommendation_service.is_model_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Recommendation service is not available. Please train the model first."
        )
    
    # Use current user if user_id not provided
    if user_id is None:
        user_id = current_user.id
    
    # Check permissions
    if user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Get hybrid recommendations
    recommendations = recommendation_service.get_hybrid_recommendations(
        user_id=user_id, 
        product_id=product_id, 
        limit=limit
    )
    
    # Get product details and reasons
    recommendation_items = []
    for rec_product_id, score in recommendations:
        rec_product = product_service.get_product_by_id(rec_product_id)
        if rec_product and rec_product.is_active:
            reason = recommendation_service.get_recommendation_reasons(product_id, rec_product_id)
            recommendation_items.append(RecommendationItem(
                product=rec_product,
                score=float(score),
                reason=reason
            ))
    
    return RecommendationResponse(
        recommendations=recommendation_items,
        recommendation_type="hybrid",
        user_id=user_id,
        product_id=product_id
    )

@router.post("/refresh-model")
async def refresh_recommendation_model(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Refresh the recommendation model (admin only)"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    recommendation_service = RecommendationService(db)
    recommendation_service.refresh_model()
    
    return {"message": "Recommendation model refreshed successfully"}

@router.get("/status")
async def get_recommendation_status(db: Session = Depends(get_db)):
    """Get recommendation service status"""
    recommendation_service = RecommendationService(db)
    
    return {
        "available": recommendation_service.is_model_available(),
        "model_path": recommendation_service.model_path
    }
