"""
ML utilities for recommendation engine
"""
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import StandardScaler
from typing import List, Dict, Tuple
import pickle
import os

class RecommendationEngine:
    """Main recommendation engine class"""
    
    def __init__(self):
        self.tfidf_vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
        self.svd = TruncatedSVD(n_components=50, random_state=42)
        self.scaler = StandardScaler()
        self.product_features = None
        self.user_item_matrix = None
        self.product_similarity_matrix = None
        self.user_similarity_matrix = None
        
    def prepare_content_features(self, products_df: pd.DataFrame) -> np.ndarray:
        """Prepare content-based features using TF-IDF"""
        # Combine title, description, and tags
        products_df['combined_text'] = (
            products_df['title'].fillna('') + ' ' +
            products_df['description'].fillna('') + ' ' +
            products_df['tags'].fillna('')
        )
        
        # Fit TF-IDF vectorizer
        tfidf_matrix = self.tfidf_vectorizer.fit_transform(products_df['combined_text'])
        
        # Apply SVD for dimensionality reduction
        tfidf_svd = self.svd.fit_transform(tfidf_matrix)
        
        return tfidf_svd
    
    def prepare_collaborative_features(self, purchase_history_df: pd.DataFrame, products_df: pd.DataFrame) -> np.ndarray:
        """Prepare collaborative filtering features"""
        # Create user-item matrix
        user_item_matrix = purchase_history_df.pivot_table(
            index='user_id', 
            columns='product_id', 
            values='quantity', 
            fill_value=0
        )
        
        # Add products that weren't purchased by any user
        all_products = set(products_df['id'])
        purchased_products = set(user_item_matrix.columns)
        missing_products = all_products - purchased_products
        
        for product_id in missing_products:
            user_item_matrix[product_id] = 0
        
        # Reorder columns to match product order
        user_item_matrix = user_item_matrix.reindex(columns=sorted(all_products), fill_value=0)
        
        self.user_item_matrix = user_item_matrix
        return user_item_matrix.values
    
    def compute_similarity_matrices(self, content_features: np.ndarray, collaborative_features: np.ndarray):
        """Compute similarity matrices for both approaches"""
        # Content-based similarity
        self.product_similarity_matrix = cosine_similarity(content_features)
        
        # Collaborative similarity
        if collaborative_features.shape[0] > 1:  # Need at least 2 users
            self.user_similarity_matrix = cosine_similarity(collaborative_features)
        else:
            self.user_similarity_matrix = np.eye(collaborative_features.shape[0])
    
    def content_based_recommendations(self, product_id: int, n_recommendations: int = 10) -> List[Tuple[int, float]]:
        """Get content-based recommendations for a product"""
        if self.product_similarity_matrix is None:
            return []
        
        # Get similarity scores for the product
        similarities = self.product_similarity_matrix[product_id]
        
        # Get top similar products (excluding the product itself)
        similar_indices = np.argsort(similarities)[::-1][1:n_recommendations+1]
        
        recommendations = [(idx, similarities[idx]) for idx in similar_indices if similarities[idx] > 0]
        return recommendations
    
    def collaborative_recommendations(self, user_id: int, n_recommendations: int = 10) -> List[Tuple[int, float]]:
        """Get collaborative filtering recommendations for a user"""
        if self.user_item_matrix is None:
            return []
        
        try:
            user_idx = self.user_item_matrix.index.get_loc(user_id)
        except KeyError:
            return []  # User not found
        
        # Get user's purchase history
        user_purchases = self.user_item_matrix.iloc[user_idx]
        
        # Find similar users
        user_similarities = self.user_similarity_matrix[user_idx]
        similar_users = np.argsort(user_similarities)[::-1][1:6]  # Top 5 similar users
        
        # Calculate recommendation scores
        recommendations = {}
        for product_id in self.user_item_matrix.columns:
            if user_purchases[product_id] == 0:  # User hasn't purchased this product
                score = 0
                for similar_user_idx in similar_users:
                    similar_user_purchases = self.user_item_matrix.iloc[similar_user_idx]
                    if similar_user_purchases[product_id] > 0:
                        score += user_similarities[similar_user_idx] * similar_user_purchases[product_id]
                
                if score > 0:
                    recommendations[product_id] = score
        
        # Sort by score and return top recommendations
        sorted_recommendations = sorted(recommendations.items(), key=lambda x: x[1], reverse=True)
        return sorted_recommendations[:n_recommendations]
    
    def hybrid_recommendations(self, user_id: int, product_id: int = None, n_recommendations: int = 10) -> List[Tuple[int, float]]:
        """Get hybrid recommendations combining content-based and collaborative filtering"""
        content_recs = []
        collaborative_recs = []
        
        if product_id is not None:
            content_recs = self.content_based_recommendations(product_id, n_recommendations)
        
        if user_id is not None:
            collaborative_recs = self.collaborative_recommendations(user_id, n_recommendations)
        
        # Combine recommendations
        combined_scores = {}
        
        # Add content-based scores
        for product_id, score in content_recs:
            combined_scores[product_id] = combined_scores.get(product_id, 0) + score * 0.6
        
        # Add collaborative scores
        for product_id, score in collaborative_recs:
            combined_scores[product_id] = combined_scores.get(product_id, 0) + score * 0.4
        
        # Sort by combined score
        sorted_recommendations = sorted(combined_scores.items(), key=lambda x: x[1], reverse=True)
        return sorted_recommendations[:n_recommendations]
    
    def save_model(self, filepath: str):
        """Save the trained model"""
        model_data = {
            'tfidf_vectorizer': self.tfidf_vectorizer,
            'svd': self.svd,
            'scaler': self.scaler,
            'product_similarity_matrix': self.product_similarity_matrix,
            'user_similarity_matrix': self.user_similarity_matrix,
            'user_item_matrix': self.user_item_matrix
        }
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
    
    def load_model(self, filepath: str):
        """Load a trained model"""
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.tfidf_vectorizer = model_data['tfidf_vectorizer']
        self.svd = model_data['svd']
        self.scaler = model_data['scaler']
        self.product_similarity_matrix = model_data['product_similarity_matrix']
        self.user_similarity_matrix = model_data['user_similarity_matrix']
        self.user_item_matrix = model_data['user_item_matrix']

def prepare_data_for_training(db_session):
    """Prepare data from database for training"""
    from app.db.models import Product, PurchaseHistory, User
    
    # Get products
    products = db_session.query(Product).filter(Product.is_active == True).all()
    products_data = []
    for product in products:
        products_data.append({
            'id': product.id,
            'title': product.title or '',
            'description': product.description or '',
            'tags': product.tags or '',
            'category_id': product.category_id
        })
    
    # Get purchase history
    purchases = db_session.query(PurchaseHistory).all()
    purchase_data = []
    for purchase in purchases:
        purchase_data.append({
            'user_id': purchase.user_id,
            'product_id': purchase.product_id,
            'quantity': purchase.quantity
        })
    
    return pd.DataFrame(products_data), pd.DataFrame(purchase_data)
