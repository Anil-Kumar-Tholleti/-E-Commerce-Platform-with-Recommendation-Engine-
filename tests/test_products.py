"""
Test product endpoints
"""
import pytest
from fastapi.testclient import TestClient

def test_get_products(client: TestClient, test_product):
    """Test getting products"""
    response = client.get("/api/v1/products/")
    
    assert response.status_code == 200
    data = response.json()
    assert "products" in data
    assert "total" in data
    assert "page" in data
    assert len(data["products"]) >= 1

def test_get_product_by_id(client: TestClient, test_product):
    """Test getting product by ID"""
    response = client.get(f"/api/v1/products/{test_product.id}")
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_product.id
    assert data["title"] == test_product.title

def test_get_nonexistent_product(client: TestClient):
    """Test getting nonexistent product"""
    response = client.get("/api/v1/products/99999")
    
    assert response.status_code == 404

def test_create_product_admin(client: TestClient, admin_token, test_category):
    """Test creating product as admin"""
    response = client.post("/api/v1/products/", json={
        "title": "New Product",
        "description": "A new test product",
        "price": 149.99,
        "stock": 5,
        "category_id": test_category.id,
        "tags": "new,test"
    }, headers={
        "Authorization": f"Bearer {admin_token}"
    })
    
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "New Product"
    assert data["price"] == 149.99

def test_create_product_customer(client: TestClient, user_token):
    """Test creating product as customer (should fail)"""
    response = client.post("/api/v1/products/", json={
        "title": "New Product",
        "description": "A new test product",
        "price": 149.99,
        "stock": 5
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    assert response.status_code == 403

def test_update_product_admin(client: TestClient, admin_token, test_product):
    """Test updating product as admin"""
    response = client.put(f"/api/v1/products/{test_product.id}", json={
        "title": "Updated Product",
        "price": 199.99
    }, headers={
        "Authorization": f"Bearer {admin_token}"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Product"
    assert data["price"] == 199.99

def test_delete_product_admin(client: TestClient, admin_token, test_product):
    """Test deleting product as admin"""
    response = client.delete(f"/api/v1/products/{test_product.id}", headers={
        "Authorization": f"Bearer {admin_token}"
    })
    
    assert response.status_code == 200
    
    # Verify product is soft deleted
    response = client.get(f"/api/v1/products/{test_product.id}")
    assert response.status_code == 404

def test_search_products(client: TestClient, test_product):
    """Test searching products"""
    response = client.get("/api/v1/products/?query=Test")
    
    assert response.status_code == 200
    data = response.json()
    assert len(data["products"]) >= 1
    assert data["products"][0]["title"] == test_product.title

def test_filter_products_by_category(client: TestClient, test_product, test_category):
    """Test filtering products by category"""
    response = client.get(f"/api/v1/products/?category_id={test_category.id}")
    
    assert response.status_code == 200
    data = response.json()
    assert len(data["products"]) >= 1
    assert data["products"][0]["category_id"] == test_category.id

def test_filter_products_by_price(client: TestClient, test_product):
    """Test filtering products by price range"""
    response = client.get(f"/api/v1/products/?min_price=50&max_price=150")
    
    assert response.status_code == 200
    data = response.json()
    for product in data["products"]:
        assert 50 <= product["price"] <= 150

def test_get_featured_products(client: TestClient, test_product):
    """Test getting featured products"""
    response = client.get("/api/v1/products/featured/list")
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

def test_get_categories(client: TestClient, test_category):
    """Test getting categories"""
    response = client.get("/api/v1/products/categories/list")
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert data[0]["name"] == test_category.name

def test_create_category_admin(client: TestClient, admin_token):
    """Test creating category as admin"""
    response = client.post("/api/v1/products/categories/", json={
        "name": "Books",
        "description": "Books and literature"
    }, headers={
        "Authorization": f"Bearer {admin_token}"
    })
    
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Books"
