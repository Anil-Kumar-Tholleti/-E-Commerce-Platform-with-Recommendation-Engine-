#!/usr/bin/env python3
"""
Script to seed the database with sample data
"""
import sys
import os

# Add the parent directory to the path so we can import app modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import sessionmaker
from app.db.session import engine
from app.db.models import User, Category, Product, PurchaseHistory
from app.core.security import get_password_hash

# Create session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def seed_data():
    """Seed the database with sample data"""
    db = SessionLocal()
    
    try:
        # Create categories
        categories = [
            Category(name="Electronics", description="Electronic devices and gadgets"),
            Category(name="Clothing", description="Fashion and apparel"),
            Category(name="Books", description="Books and literature"),
            Category(name="Home & Garden", description="Home improvement and gardening"),
            Category(name="Sports", description="Sports and outdoor equipment"),
            Category(name="Beauty & Health", description="Beauty products and health items"),
            Category(name="Toys & Games", description="Toys, games, and entertainment"),
            Category(name="Food & Beverages", description="Food items and beverages"),
            Category(name="Automotive", description="Car accessories and automotive parts"),
            Category(name="Office Supplies", description="Office equipment and supplies"),
        ]
        
        for category in categories:
            db.add(category)
        db.commit()
        
        # Create users
        users = [
            User(
                email="admin@ecommerce.com",
                username="admin",
                full_name="Sarah Johnson",
                hashed_password=get_password_hash("admin123"),
                role="admin",
                is_active=True
            ),
            User(
                email="john.doe@email.com",
                username="johndoe",
                full_name="John Doe",
                hashed_password=get_password_hash("password123"),
                role="customer",
                is_active=True
            ),
            User(
                email="jane.smith@email.com",
                username="janesmith",
                full_name="Jane Smith",
                hashed_password=get_password_hash("password123"),
                role="customer",
                is_active=True
            ),
            User(
                email="mike.wilson@email.com",
                username="mikewilson",
                full_name="Mike Wilson",
                hashed_password=get_password_hash("password123"),
                role="customer",
                is_active=True
            ),
            User(
                email="emily.brown@email.com",
                username="emilybrown",
                full_name="Emily Brown",
                hashed_password=get_password_hash("password123"),
                role="customer",
                is_active=True
            ),
            User(
                email="david.lee@email.com",
                username="davidlee",
                full_name="David Lee",
                hashed_password=get_password_hash("password123"),
                role="customer",
                is_active=True
            ),
        ]
        
        for user in users:
            db.add(user)
        db.commit()
        
        # Create products
        products = [
            # Electronics
            Product(
                title="iPhone 15 Pro",
                description="Latest iPhone with A17 Pro chip, titanium design, and advanced camera system",
                price=999.99,
                stock=45,
                category_id=categories[0].id,
                tags="smartphone,apple,iphone,premium",
                is_active=True
            ),
            Product(
                title="MacBook Pro 16-inch",
                description="Powerful laptop with M3 Pro chip, perfect for professionals and creators",
                price=2499.99,
                stock=12,
                category_id=categories[0].id,
                tags="laptop,apple,macbook,professional",
                is_active=True
            ),
            Product(
                title="Samsung Galaxy S24 Ultra",
                description="Premium Android smartphone with S Pen and advanced photography features",
                price=1199.99,
                stock=28,
                category_id=categories[0].id,
                tags="smartphone,samsung,android,premium",
                is_active=True
            ),
            Product(
                title="Sony WH-1000XM5 Headphones",
                description="Industry-leading noise canceling wireless headphones with 30-hour battery",
                price=399.99,
                stock=35,
                category_id=categories[0].id,
                tags="headphones,wireless,noise-canceling,premium",
                is_active=True
            ),
            Product(
                title="iPad Air 5th Gen",
                description="Powerful tablet with M1 chip, perfect for work and creativity",
                price=599.99,
                stock=22,
                category_id=categories[0].id,
                tags="tablet,apple,ipad,portable",
                is_active=True
            ),
            Product(
                title="Dell XPS 13",
                description="Ultra-thin laptop with stunning display and all-day battery life",
                price=1299.99,
                stock=18,
                category_id=categories[0].id,
                tags="laptop,dell,windows,portable",
                is_active=True
            ),
            
            # Clothing
            Product(
                title="Nike Air Max 270",
                description="Comfortable running shoes with Max Air cushioning for all-day comfort",
                price=150.00,
                stock=65,
                category_id=categories[1].id,
                tags="shoes,nike,running,athletic",
                is_active=True
            ),
            Product(
                title="Levi's 501 Original Jeans",
                description="Classic straight-fit jeans made from 100% cotton denim",
                price=89.99,
                stock=120,
                category_id=categories[1].id,
                tags="jeans,levis,denim,classic",
                is_active=True
            ),
            Product(
                title="Adidas Ultraboost 22",
                description="High-performance running shoes with responsive Boost midsole",
                price=180.00,
                stock=42,
                category_id=categories[1].id,
                tags="shoes,adidas,running,performance",
                is_active=True
            ),
            Product(
                title="Patagonia Better Sweater",
                description="Sustainable fleece jacket made from recycled materials",
                price=99.00,
                stock=38,
                category_id=categories[1].id,
                tags="jacket,patagonia,fleece,sustainable",
                is_active=True
            ),
            Product(
                title="Uniqlo Heattech T-Shirt",
                description="Moisture-wicking base layer perfect for layering in cold weather",
                price=19.90,
                stock=85,
                category_id=categories[1].id,
                tags="tshirt,uniqlo,heattech,base-layer",
                is_active=True
            ),
            
            # Books
            Product(
                title="Clean Code: A Handbook of Agile Software Craftsmanship",
                description="Essential guide for writing clean, maintainable code",
                price=49.99,
                stock=25,
                category_id=categories[2].id,
                tags="book,programming,software,clean-code",
                is_active=True
            ),
            Product(
                title="The Lean Startup",
                description="How today's entrepreneurs use continuous innovation to create successful businesses",
                price=16.99,
                stock=40,
                category_id=categories[2].id,
                tags="book,business,entrepreneurship,startup",
                is_active=True
            ),
            Product(
                title="Atomic Habits",
                description="An easy and proven way to build good habits and break bad ones",
                price=18.99,
                stock=55,
                category_id=categories[2].id,
                tags="book,self-help,habits,productivity",
                is_active=True
            ),
            Product(
                title="Python Crash Course",
                description="A hands-on, project-based introduction to programming",
                price=39.99,
                stock=30,
                category_id=categories[2].id,
                tags="book,programming,python,beginner",
                is_active=True
            ),
            
            # Home & Garden
            Product(
                title="Dyson V15 Detect Cordless Vacuum",
                description="Powerful cordless vacuum with laser dust detection and 60-minute runtime",
                price=649.99,
                stock=15,
                category_id=categories[3].id,
                tags="vacuum,dyson,cordless,premium",
                is_active=True
            ),
            Product(
                title="KitchenAid Stand Mixer",
                description="Professional-grade stand mixer perfect for baking and cooking",
                price=329.99,
                stock=20,
                category_id=categories[3].id,
                tags="mixer,kitchenaid,baking,kitchen",
                is_active=True
            ),
            Product(
                title="Philips Hue Smart Bulbs",
                description="Smart LED bulbs with millions of colors and voice control",
                price=49.99,
                stock=60,
                category_id=categories[3].id,
                tags="smart-bulbs,philips,hue,smart-home",
                is_active=True
            ),
            Product(
                title="Weber Genesis II Gas Grill",
                description="Premium gas grill with GS4 grilling system and smart features",
                price=799.99,
                stock=8,
                category_id=categories[3].id,
                tags="grill,weber,gas,outdoor",
                is_active=True
            ),
            
            # Sports
            Product(
                title="Peloton Bike+",
                description="Premium exercise bike with rotating touchscreen and live classes",
                price=2495.00,
                stock=5,
                category_id=categories[4].id,
                tags="exercise-bike,peloton,fitness,premium",
                is_active=True
            ),
            Product(
                title="Wilson Pro Staff Tennis Racket",
                description="Professional tennis racket used by top players worldwide",
                price=249.99,
                stock=25,
                category_id=categories[4].id,
                tags="tennis,racket,wilson,professional",
                is_active=True
            ),
            Product(
                title="Yeti Rambler Tumbler",
                description="Insulated stainless steel tumbler that keeps drinks cold for hours",
                price=35.00,
                stock=80,
                category_id=categories[4].id,
                tags="tumbler,yeti,insulated,stainless-steel",
                is_active=True
            ),
            
            # Beauty & Health
            Product(
                title="Dyson Supersonic Hair Dryer",
                description="Revolutionary hair dryer that protects hair from extreme heat damage",
                price=399.99,
                stock=18,
                category_id=categories[5].id,
                tags="hair-dryer,dyson,beauty,hair-care",
                is_active=True
            ),
            Product(
                title="The Ordinary Niacinamide 10% + Zinc 1%",
                description="High-strength vitamin and mineral blemish formula",
                price=12.90,
                stock=45,
                category_id=categories[5].id,
                tags="skincare,ordinary,niacinamide,acne",
                is_active=True
            ),
            
            # Toys & Games
            Product(
                title="LEGO Creator Expert Modular Building",
                description="Detailed modular building set perfect for adult LEGO enthusiasts",
                price=199.99,
                stock=12,
                category_id=categories[6].id,
                tags="lego,building,modular,adult",
                is_active=True
            ),
            Product(
                title="Nintendo Switch OLED",
                description="Gaming console with vibrant OLED screen and enhanced audio",
                price=349.99,
                stock=22,
                category_id=categories[6].id,
                tags="gaming,nintendo,switch,console",
                is_active=True
            ),
            
            # Food & Beverages
            Product(
                title="Blue Bottle Coffee Subscription",
                description="Monthly subscription to premium single-origin coffee beans",
                price=24.99,
                stock=100,
                category_id=categories[7].id,
                tags="coffee,subscription,premium,beans",
                is_active=True
            ),
            
            # Automotive
            Product(
                title="WeatherTech Floor Mats",
                description="Custom-fit floor mats that protect your vehicle's interior",
                price=129.99,
                stock=35,
                category_id=categories[8].id,
                tags="floor-mats,weathertech,automotive,protection",
                is_active=True
            ),
            
            # Office Supplies
            Product(
                title="Herman Miller Aeron Chair",
                description="Ergonomic office chair designed for all-day comfort and support",
                price=1295.00,
                stock=8,
                category_id=categories[9].id,
                tags="office-chair,herman-miller,ergonomic,premium",
                is_active=True
            ),
            Product(
                title="Apple Magic Keyboard",
                description="Wireless keyboard with rechargeable battery and scissor mechanism",
                price=99.00,
                stock=25,
                category_id=categories[9].id,
                tags="keyboard,apple,wireless,rechargeable",
                is_active=True
            ),
        ]
        
        for product in products:
            db.add(product)
        db.commit()
        
        # Create some purchase history for recommendations
        purchase_history = [
            # John Doe's purchases
            PurchaseHistory(user_id=users[1].id, product_id=products[0].id, quantity=1),  # iPhone 15 Pro
            PurchaseHistory(user_id=users[1].id, product_id=products[6].id, quantity=1),  # Nike Air Max 270
            PurchaseHistory(user_id=users[1].id, product_id=products[12].id, quantity=1), # Clean Code book
            PurchaseHistory(user_id=users[1].id, product_id=products[3].id, quantity=1),  # Sony Headphones
            
            # Jane Smith's purchases
            PurchaseHistory(user_id=users[2].id, product_id=products[1].id, quantity=1),  # MacBook Pro
            PurchaseHistory(user_id=users[2].id, product_id=products[7].id, quantity=1),  # Levi's Jeans
            PurchaseHistory(user_id=users[2].id, product_id=products[13].id, quantity=1), # The Lean Startup
            PurchaseHistory(user_id=users[2].id, product_id=products[19].id, quantity=1), # Peloton Bike
            
            # Mike Wilson's purchases
            PurchaseHistory(user_id=users[3].id, product_id=products[2].id, quantity=1),  # Samsung Galaxy
            PurchaseHistory(user_id=users[3].id, product_id=products[8].id, quantity=1),  # Adidas Ultraboost
            PurchaseHistory(user_id=users[3].id, product_id=products[20].id, quantity=1), # Wilson Tennis Racket
            PurchaseHistory(user_id=users[3].id, product_id=products[21].id, quantity=2), # Yeti Tumblers
            
            # Emily Brown's purchases
            PurchaseHistory(user_id=users[4].id, product_id=products[4].id, quantity=1),  # iPad Air
            PurchaseHistory(user_id=users[4].id, product_id=products[9].id, quantity=1),  # Patagonia Sweater
            PurchaseHistory(user_id=users[4].id, product_id=products[14].id, quantity=1), # Atomic Habits
            PurchaseHistory(user_id=users[4].id, product_id=products[22].id, quantity=1), # Dyson Hair Dryer
            
            # David Lee's purchases
            PurchaseHistory(user_id=users[5].id, product_id=products[5].id, quantity=1),  # Dell XPS
            PurchaseHistory(user_id=users[5].id, product_id=products[10].id, quantity=1), # Uniqlo T-Shirt
            PurchaseHistory(user_id=users[5].id, product_id=products[15].id, quantity=1), # Python Crash Course
            PurchaseHistory(user_id=users[5].id, product_id=products[23].id, quantity=1), # The Ordinary Skincare
        ]
        
        for purchase in purchase_history:
            db.add(purchase)
        db.commit()
        
        print("✅ Realistic e-commerce data seeded successfully!")
        print(f"📊 Created:")
        print(f"   - {len(categories)} categories (Electronics, Clothing, Books, Home & Garden, Sports, Beauty & Health, Toys & Games, Food & Beverages, Automotive, Office Supplies)")
        print(f"   - {len(users)} users (1 admin, 5 customers)")
        print(f"   - {len(products)} realistic products with authentic brands and pricing")
        print(f"   - {len(purchase_history)} purchase records for AI recommendations")
        print("\n🔑 Login credentials:")
        print("   Admin: admin@ecommerce.com / admin123")
        print("   Customer 1: john.doe@email.com / password123")
        print("   Customer 2: jane.smith@email.com / password123")
        print("   Customer 3: mike.wilson@email.com / password123")
        print("   Customer 4: emily.brown@email.com / password123")
        print("   Customer 5: david.lee@email.com / password123")
        print("\n🛍️ Product highlights:")
        print("   - Premium electronics (iPhone 15 Pro, MacBook Pro, Samsung Galaxy)")
        print("   - Popular clothing brands (Nike, Adidas, Levi's, Patagonia)")
        print("   - Best-selling books (Clean Code, Atomic Habits, The Lean Startup)")
        print("   - High-end home products (Dyson, KitchenAid, Weber)")
        print("   - Professional sports equipment (Peloton, Wilson, Yeti)")
        print("   - Beauty and health products (Dyson Hair Dryer, The Ordinary)")
        print("   - Gaming and entertainment (Nintendo Switch, LEGO)")
        print("   - Office and automotive accessories")
        
    except Exception as e:
        print(f"❌ Error seeding data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_data()
