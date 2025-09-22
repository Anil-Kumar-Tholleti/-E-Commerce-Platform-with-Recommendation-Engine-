"""
Script to train recommendation models
"""
import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os
import sys

# Add the parent directory to the path so we can import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.config import settings
from ml.utils import RecommendationEngine, prepare_data_for_training

def train_recommendation_model():
    """Train the recommendation model"""
    print("Starting recommendation model training...")
    
    # Create database connection
    engine = create_engine(settings.DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    with SessionLocal() as db:
        # Prepare data
        print("Preparing data from database...")
        products_df, purchase_history_df = prepare_data_for_training(db)
        
        if products_df.empty:
            print("No products found in database. Please add some products first.")
            return
        
        print(f"Found {len(products_df)} products and {len(purchase_history_df)} purchase records")
        
        # Initialize recommendation engine
        rec_engine = RecommendationEngine()
        
        # Prepare features
        print("Preparing content-based features...")
        content_features = rec_engine.prepare_content_features(products_df)
        
        print("Preparing collaborative features...")
        collaborative_features = rec_engine.prepare_collaborative_features(purchase_history_df, products_df)
        
        # Compute similarity matrices
        print("Computing similarity matrices...")
        rec_engine.compute_similarity_matrices(content_features, collaborative_features)
        
        # Save model
        model_path = os.path.join(settings.ML_MODEL_PATH, "recommendation_model.pkl")
        print(f"Saving model to {model_path}...")
        rec_engine.save_model(model_path)
        
        print("Model training completed successfully!")
        
        # Test recommendations
        print("\nTesting recommendations...")
        if len(products_df) > 0:
            test_product_id = products_df.iloc[0]['id']
            content_recs = rec_engine.content_based_recommendations(test_product_id, 5)
            print(f"Content-based recommendations for product {test_product_id}: {content_recs}")
        
        if len(purchase_history_df) > 0:
            test_user_id = purchase_history_df.iloc[0]['user_id']
            collab_recs = rec_engine.collaborative_recommendations(test_user_id, 5)
            print(f"Collaborative recommendations for user {test_user_id}: {collab_recs}")

if __name__ == "__main__":
    train_recommendation_model()
