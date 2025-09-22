"""
Test authentication endpoints
"""
import pytest
from fastapi.testclient import TestClient

def test_register_user(client: TestClient):
    """Test user registration"""
    response = client.post("/api/v1/auth/register", json={
        "email": "newuser@example.com",
        "username": "newuser",
        "full_name": "New User",
        "password": "password123"
    })
    
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "newuser@example.com"
    assert data["username"] == "newuser"
    assert data["role"] == "customer"
    assert "id" in data

def test_register_duplicate_email(client: TestClient, test_user):
    """Test registration with duplicate email"""
    response = client.post("/api/v1/auth/register", json={
        "email": test_user.email,
        "username": "differentuser",
        "full_name": "Different User",
        "password": "password123"
    })
    
    assert response.status_code == 400
    assert "Email already registered" in response.json()["detail"]

def test_register_duplicate_username(client: TestClient, test_user):
    """Test registration with duplicate username"""
    response = client.post("/api/v1/auth/register", json={
        "email": "different@example.com",
        "username": test_user.username,
        "full_name": "Different User",
        "password": "password123"
    })
    
    assert response.status_code == 400
    assert "Username already taken" in response.json()["detail"]

def test_login_success(client: TestClient, test_user):
    """Test successful login"""
    response = client.post("/api/v1/auth/login", data={
        "username": test_user.username,
        "password": "secret"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_invalid_credentials(client: TestClient, test_user):
    """Test login with invalid credentials"""
    response = client.post("/api/v1/auth/login", data={
        "username": test_user.username,
        "password": "wrongpassword"
    })
    
    assert response.status_code == 401
    assert "Incorrect username or password" in response.json()["detail"]

def test_login_inactive_user(client: TestClient, db_session, test_user):
    """Test login with inactive user"""
    test_user.is_active = False
    db_session.commit()
    
    response = client.post("/api/v1/auth/login", data={
        "username": test_user.username,
        "password": "secret"
    })
    
    assert response.status_code == 400
    assert "Inactive user" in response.json()["detail"]

def test_get_current_user(client: TestClient, user_token):
    """Test getting current user info"""
    response = client.get("/api/v1/auth/me", headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "testuser"
    assert data["email"] == "test@example.com"

def test_get_current_user_invalid_token(client: TestClient):
    """Test getting current user with invalid token"""
    response = client.get("/api/v1/auth/me", headers={
        "Authorization": "Bearer invalid_token"
    })
    
    assert response.status_code == 401

def test_update_current_user(client: TestClient, user_token):
    """Test updating current user info"""
    response = client.put("/api/v1/auth/me", json={
        "full_name": "Updated Name"
    }, headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Updated Name"

def test_get_all_users_admin(client: TestClient, admin_token):
    """Test getting all users as admin"""
    response = client.get("/api/v1/auth/users", headers={
        "Authorization": f"Bearer {admin_token}"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

def test_get_all_users_customer(client: TestClient, user_token):
    """Test getting all users as customer (should fail)"""
    response = client.get("/api/v1/auth/users", headers={
        "Authorization": f"Bearer {user_token}"
    })
    
    assert response.status_code == 403
