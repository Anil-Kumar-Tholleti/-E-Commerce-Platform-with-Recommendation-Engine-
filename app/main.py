"""
Main FastAPI application entry point
"""
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
import os

from app.core.config import settings
from app.api.v1 import auth, products, cart, orders, admin, recommendations
from app.db.session import engine
from app.db import models

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="E-Commerce Platform with Recommendation Engine",
    description="A full-stack e-commerce platform with AI-powered product recommendations",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Templates
templates = Jinja2Templates(directory="app/templates")

# Include API routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["authentication"])
app.include_router(products.router, prefix="/api/v1/products", tags=["products"])
app.include_router(cart.router, prefix="/api/v1/cart", tags=["cart"])
app.include_router(orders.router, prefix="/api/v1/orders", tags=["orders"])
app.include_router(admin.router, prefix="/api/v1/admin", tags=["admin"])
app.include_router(recommendations.router, prefix="/api/v1/recommendations", tags=["recommendations"])

@app.get("/")
async def root(request: Request):
    """Serve the main page"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/login")
async def login_page(request: Request):
    """Serve the login page"""
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/register")
async def register_page(request: Request):
    """Serve the register page"""
    return templates.TemplateResponse("register.html", {"request": request})

@app.get("/products")
async def products_page(request: Request):
    """Serve the products page"""
    return templates.TemplateResponse("products.html", {"request": request})

@app.get("/products/{product_id}")
async def product_detail_page(request: Request, product_id: int):
    """Serve the product detail page"""
    return templates.TemplateResponse("product_detail.html", {"request": request, "product_id": product_id})

@app.get("/cart")
async def cart_page(request: Request):
    """Serve the cart page"""
    return templates.TemplateResponse("cart.html", {"request": request})

@app.get("/checkout")
async def checkout_page(request: Request):
    """Serve the checkout page"""
    return templates.TemplateResponse("checkout.html", {"request": request})

@app.get("/orders")
async def orders_page(request: Request):
    """Serve the orders page"""
    return templates.TemplateResponse("orders.html", {"request": request})

@app.get("/admin")
async def admin_page(request: Request):
    """Serve the admin dashboard page"""
    return templates.TemplateResponse("admin.html", {"request": request})

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "E-Commerce API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
