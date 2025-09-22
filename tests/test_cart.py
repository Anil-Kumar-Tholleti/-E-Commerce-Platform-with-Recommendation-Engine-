"""
Test cart endpoints
"""
import pytest
from fastapi.testclient import TestClient

def test_add_to_cart(client: TestClient, user_token, test_product):
    """Test adding item to cart"""
    response = client.post("/api/v1/cart/add", json={
        "product_id": test_product.id,
        "quantity": 2
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    assert response.status_code == 201
    data = response.json()
    assert data["product_id"] == test_product.id
    assert data["quantity"] == 2

def test_add_to_cart_insufficient_stock(client: TestClient, user_token, test_product):
    """Test adding item to cart with insufficient stock"""
    response = client.post("/api/v1/cart/add", json={
        "product_id": test_product.id,
        "quantity": 999  # More than available stock
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    assert response.status_code == 400
    assert "Insufficient stock" in response.json()["detail"]

def test_add_to_cart_nonexistent_product(client: TestClient, user_token):
    """Test adding nonexistent product to cart"""
    response = client.post("/api/v1/cart/add", json={
        "product_id": 99999,
        "quantity": 1
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    assert response.status_code == 404

def test_get_cart(client: TestClient, user_token, test_product):
    """Test getting cart items"""
    # First add an item to cart
    client.post("/api/v1/cart/add", json={
        "product_id": test_product.id,
        "quantity": 1
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    response = client.get("/api/v1/cart/", headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total_items" in data
    assert "total_amount" in data
    assert len(data["items"]) >= 1

def test_update_cart_item(client: TestClient, user_token, test_product):
    """Test updating cart item quantity"""
    # First add an item to cart
    client.post("/api/v1/cart/add", json={
        "product_id": test_product.id,
        "quantity": 1
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    response = client.put(f"/api/v1/cart/update/{test_product.id}", json={
        "quantity": 3
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["quantity"] == 3

def test_update_cart_item_insufficient_stock(client: TestClient, user_token, test_product):
    """Test updating cart item with insufficient stock"""
    # First add an item to cart
    client.post("/api/v1/cart/add", json={
        "product_id": test_product.id,
        "quantity": 1
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    response = client.put(f"/api/v1/cart/update/{test_product.id}", json={
        "quantity": 999  # More than available stock
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    assert response.status_code == 400
    assert "Insufficient stock" in response.json()["detail"]

def test_remove_from_cart(client: TestClient, user_token, test_product):
    """Test removing item from cart"""
    # First add an item to cart
    client.post("/api/v1/cart/add", json={
        "product_id": test_product.id,
        "quantity": 1
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    response = client.delete(f"/api/v1/cart/remove/{test_product.id}", headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    assert response.status_code == 200
    
    # Verify item is removed
    cart_response = client.get("/api/v1/cart/", headers={
        "Authorization": f"Bearer {user_token}"
    })
    assert cart_response.status_code == 200
    cart_data = cart_response.json()
    assert cart_data["total_items"] == 0

def test_clear_cart(client: TestClient, user_token, test_product):
    """Test clearing cart"""
    # First add an item to cart
    client.post("/api/v1/cart/add", json={
        "product_id": test_product.id,
        "quantity": 1
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    response = client.delete("/api/v1/cart/clear", headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    assert response.status_code == 200
    
    # Verify cart is cleared
    cart_response = client.get("/api/v1/cart/", headers={
        "Authorization": f"Bearer {user_token}"
    })
    assert cart_response.status_code == 200
    cart_data = cart_response.json()
    assert cart_data["total_items"] == 0

def test_validate_cart(client: TestClient, user_token, test_product):
    """Test cart validation"""
    # First add an item to cart
    client.post("/api/v1/cart/add", json={
        "product_id": test_product.id,
        "quantity": 1
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    response = client.get("/api/v1/cart/validate", headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "valid" in data
    assert "errors" in data

def test_add_to_cart_unauthorized(client: TestClient, test_product):
    """Test adding to cart without authentication"""
    response = client.post("/api/v1/cart/add", json={
        "product_id": test_product.id,
        "quantity": 1
    })
    
    assert response.status_code == 401
