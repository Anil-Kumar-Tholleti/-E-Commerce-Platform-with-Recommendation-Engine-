"""
Test order endpoints
"""
import pytest
from fastapi.testclient import TestClient

def test_create_order_from_cart(client: TestClient, user_token, test_product):
    """Test creating order from cart"""
    # First add item to cart
    client.post("/api/v1/cart/add", json={
        "product_id": test_product.id,
        "quantity": 2
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    response = client.post("/api/v1/orders/create", json={
        "shipping_address": "123 Test St, Test City, TC 12345",
        "payment_method": "credit_card"
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    assert response.status_code == 201
    data = response.json()
    assert data["total_amount"] == test_product.price * 2
    assert data["status"] == "pending"
    assert len(data["order_items"]) == 1

def test_create_order_empty_cart(client: TestClient, user_token):
    """Test creating order with empty cart"""
    response = client.post("/api/v1/orders/create", json={
        "shipping_address": "123 Test St, Test City, TC 12345",
        "payment_method": "credit_card"
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    assert response.status_code == 400
    assert "Cart is empty" in response.json()["detail"]

def test_get_user_orders(client: TestClient, user_token, test_product):
    """Test getting user orders"""
    # First create an order
    client.post("/api/v1/cart/add", json={
        "product_id": test_product.id,
        "quantity": 1
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    client.post("/api/v1/orders/create", json={
        "shipping_address": "123 Test St, Test City, TC 12345",
        "payment_method": "credit_card"
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    response = client.get("/api/v1/orders/", headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "orders" in data
    assert "total" in data
    assert len(data["orders"]) >= 1

def test_get_order_by_id(client: TestClient, user_token, test_product):
    """Test getting order by ID"""
    # First create an order
    client.post("/api/v1/cart/add", json={
        "product_id": test_product.id,
        "quantity": 1
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    order_response = client.post("/api/v1/orders/create", json={
        "shipping_address": "123 Test St, Test City, TC 12345",
        "payment_method": "credit_card"
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    order_id = order_response.json()["id"]
    
    response = client.get(f"/api/v1/orders/{order_id}", headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == order_id

def test_get_order_by_id_unauthorized(client: TestClient, user_token, admin_token, test_product):
    """Test getting order by ID with unauthorized access"""
    # Create order with user
    client.post("/api/v1/cart/add", json={
        "product_id": test_product.id,
        "quantity": 1
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    order_response = client.post("/api/v1/orders/create", json={
        "shipping_address": "123 Test St, Test City, TC 12345",
        "payment_method": "credit_card"
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    order_id = order_response.json()["id"]
    
    # Try to access with different user (should fail)
    response = client.get(f"/api/v1/orders/{order_id}", headers={
        "Authorization": f"Bearer {admin_token}"
    })
    
    assert response.status_code == 403

def test_cancel_order(client: TestClient, user_token, test_product):
    """Test cancelling an order"""
    # First create an order
    client.post("/api/v1/cart/add", json={
        "product_id": test_product.id,
        "quantity": 1
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    order_response = client.post("/api/v1/orders/create", json={
        "shipping_address": "123 Test St, Test City, TC 12345",
        "payment_method": "credit_card"
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    order_id = order_response.json()["id"]
    
    response = client.post(f"/api/v1/orders/{order_id}/cancel", headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    assert response.status_code == 200
    
    # Verify order is cancelled
    order_response = client.get(f"/api/v1/orders/{order_id}", headers={
        "Authorization": f"Bearer {user_token}"
    })
    assert order_response.json()["status"] == "cancelled"

def test_process_payment(client: TestClient, user_token, test_product):
    """Test processing payment"""
    # First create an order
    client.post("/api/v1/cart/add", json={
        "product_id": test_product.id,
        "quantity": 1
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    order_response = client.post("/api/v1/orders/create", json={
        "shipping_address": "123 Test St, Test City, TC 12345",
        "payment_method": "credit_card"
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    order_id = order_response.json()["id"]
    
    response = client.post(f"/api/v1/orders/{order_id}/payment", json={
        "order_id": order_id,
        "payment_method": "credit_card",
        "amount": test_product.price
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "success" in data
    assert "message" in data

def test_process_payment_wrong_amount(client: TestClient, user_token, test_product):
    """Test processing payment with wrong amount"""
    # First create an order
    client.post("/api/v1/cart/add", json={
        "product_id": test_product.id,
        "quantity": 1
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    order_response = client.post("/api/v1/orders/create", json={
        "shipping_address": "123 Test St, Test City, TC 12345",
        "payment_method": "credit_card"
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    order_id = order_response.json()["id"]
    
    response = client.post(f"/api/v1/orders/{order_id}/payment", json={
        "order_id": order_id,
        "payment_method": "credit_card",
        "amount": 999.99  # Wrong amount
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    assert response.status_code == 400
    assert "Payment amount does not match order total" in response.json()["detail"]

def test_get_all_orders_admin(client: TestClient, admin_token, user_token, test_product):
    """Test getting all orders as admin"""
    # First create an order
    client.post("/api/v1/cart/add", json={
        "product_id": test_product.id,
        "quantity": 1
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    client.post("/api/v1/orders/create", json={
        "shipping_address": "123 Test St, Test City, TC 12345",
        "payment_method": "credit_card"
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    response = client.get("/api/v1/orders/admin/all", headers={
        "Authorization": f"Bearer {admin_token}"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "orders" in data
    assert "total" in data

def test_get_order_statistics_admin(client: TestClient, admin_token, user_token, test_product):
    """Test getting order statistics as admin"""
    # First create an order
    client.post("/api/v1/cart/add", json={
        "product_id": test_product.id,
        "quantity": 1
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    client.post("/api/v1/orders/create", json={
        "shipping_address": "123 Test St, Test City, TC 12345",
        "payment_method": "credit_card"
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    response = client.get("/api/v1/orders/admin/statistics", headers={
        "Authorization": f"Bearer {admin_token}"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "total_orders" in data
    assert "pending_orders" in data
    assert "confirmed_orders" in data
    assert "cancelled_orders" in data
    assert "total_revenue" in data
