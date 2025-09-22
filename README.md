# 🛒 E-Commerce Platform with Recommendation Engine

A comprehensive full-stack e-commerce platform built with FastAPI, PostgreSQL, Bootstrap, and AI-powered recommendation system using Scikit-learn.

## 🚀 Features

### 🔐 Authentication & Authorization
- **JWT-based authentication** with secure token management
- **Role-based access control** (Customer & Admin roles)
- User registration, login, and profile management
- Password hashing with bcrypt

### 🛍️ Product Management
- **Complete CRUD operations** for products and categories
- **Advanced search and filtering** by category, price range, tags
- **Pagination** for large product catalogs
- **Image support** for products
- **Stock management** with real-time updates

### 🛒 Shopping Cart & Checkout
- **Persistent cart** across sessions
- **Real-time cart updates** with quantity management
- **Stock validation** during checkout
- **Order creation** with transaction safety
- **Mock payment integration** (easily extensible to real payment gateways)

### 📦 Order Management
- **Order tracking** with status updates (Pending, Confirmed, Cancelled)
- **Order history** for customers
- **Admin order management** with bulk operations
- **Order statistics** and analytics

### 🤖 AI-Powered Recommendation Engine
- **Content-based filtering** using TF-IDF and cosine similarity
- **Collaborative filtering** based on purchase history
- **Hybrid recommendations** combining both approaches
- **Precomputed recommendations** for fast response times
- **Similar product suggestions** for each product

### 📊 Admin Dashboard
- **Sales analytics** with monthly trends
- **Product performance** metrics
- **Category analytics**
- **Low stock alerts**
- **User management**
- **Order statistics**

### 🎨 Modern Frontend
- **Responsive Bootstrap 5** design
- **Interactive JavaScript** with fetch API
- **Real-time updates** without page refresh
- **Mobile-friendly** interface
- **Modern UI/UX** with smooth animations

## 🛠️ Tech Stack

### Backend
- **FastAPI** - Modern, fast web framework for building APIs
- **SQLAlchemy** - SQL toolkit and ORM
- **PostgreSQL** - Robust relational database
- **Alembic** - Database migration tool
- **JWT** - JSON Web Tokens for authentication
- **Pydantic** - Data validation using Python type annotations

### Frontend
- **Bootstrap 5** - CSS framework for responsive design
- **JavaScript (ES6+)** - Modern JavaScript with fetch API
- **Font Awesome** - Icon library
- **Custom CSS** - Styled components and animations

### AI/ML
- **Scikit-learn** - Machine learning library
- **Pandas** - Data manipulation and analysis
- **NumPy** - Numerical computing
- **TF-IDF** - Text feature extraction
- **Cosine Similarity** - Recommendation algorithms

### Testing
- **pytest** - Testing framework
- **TestClient** - FastAPI testing utilities
- **SQLite** - In-memory testing database

## 📁 Project Structure

```
ecommerce-reco/
├── app/
│   ├── main.py                 # FastAPI application entry point
│   ├── core/                   # Core configuration and security
│   │   ├── config.py           # Application settings
│   │   └── security.py         # JWT and password utilities
│   ├── db/                     # Database configuration
│   │   ├── base.py             # Base model class
│   │   ├── models.py           # SQLAlchemy models
│   │   └── session.py          # Database session management
│   ├── api/v1/                 # API endpoints
│   │   ├── auth.py             # Authentication endpoints
│   │   ├── products.py         # Product management endpoints
│   │   ├── cart.py             # Shopping cart endpoints
│   │   ├── orders.py           # Order management endpoints
│   │   ├── admin.py            # Admin dashboard endpoints
│   │   └── recommendations.py # Recommendation endpoints
│   ├── schemas/                # Pydantic schemas
│   │   ├── user.py             # User-related schemas
│   │   ├── product.py          # Product-related schemas
│   │   ├── cart.py             # Cart-related schemas
│   │   ├── order.py            # Order-related schemas
│   │   └── recommendation.py  # Recommendation schemas
│   ├── services/               # Business logic layer
│   │   ├── user_service.py    # User business logic
│   │   ├── product_service.py # Product business logic
│   │   ├── cart_service.py    # Cart business logic
│   │   ├── order_service.py   # Order business logic
│   │   └── recommendation_service.py # Recommendation logic
│   ├── static/                # Static files
│   │   ├── css/style.css      # Custom CSS
│   │   └── js/app.js          # JavaScript functionality
│   └── templates/             # HTML templates
│       ├── base.html          # Base template
│       ├── index.html         # Home page
│       ├── login.html         # Login page
│       ├── register.html      # Registration page
│       ├── products.html      # Products listing
│       ├── product_detail.html # Product details
│       └── cart.html          # Shopping cart
├── ml/                        # Machine learning components
│   ├── train_recommenders.py  # Model training script
│   └── utils.py               # ML utilities and algorithms
├── tests/                     # Test suite
│   ├── conftest.py            # Test configuration
│   ├── test_auth.py           # Authentication tests
│   ├── test_products.py       # Product tests
│   ├── test_cart.py           # Cart tests
│   └── test_orders.py         # Order tests
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- PostgreSQL 12+
- pip (Python package manager)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ecommerce-reco
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials
   ```

5. **Set up PostgreSQL database**
   ```bash
   createdb ecommerce_db
   ```

6. **Run database migrations**
   ```bash
   alembic upgrade head
   ```

7. **Start the application**
   ```bash
   uvicorn app.main:app --reload
   ```

8. **Access the application**
   - Frontend: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
   - Admin Panel: http://localhost:8000/admin

### Training the Recommendation Model

1. **Add some sample data** (products and purchase history)

2. **Train the recommendation model**
   ```bash
   python ml/train_recommenders.py
   ```

3. **The model will be saved** to `ml/models/recommendation_model.pkl`

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/test_auth.py

# Run with verbose output
pytest -v
```

## 📊 API Endpoints

### Authentication
- `POST /api/v1/auth/register` - User registration
- `POST /api/v1/auth/login` - User login
- `GET /api/v1/auth/me` - Get current user
- `PUT /api/v1/auth/me` - Update user profile

### Products
- `GET /api/v1/products/` - List products with search/filter
- `GET /api/v1/products/{id}` - Get product details
- `POST /api/v1/products/` - Create product (Admin)
- `PUT /api/v1/products/{id}` - Update product (Admin)
- `DELETE /api/v1/products/{id}` - Delete product (Admin)

### Cart
- `GET /api/v1/cart/` - Get cart items
- `POST /api/v1/cart/add` - Add item to cart
- `PUT /api/v1/cart/update/{product_id}` - Update cart item
- `DELETE /api/v1/cart/remove/{product_id}` - Remove item from cart
- `DELETE /api/v1/cart/clear` - Clear cart

### Orders
- `GET /api/v1/orders/` - Get user orders
- `POST /api/v1/orders/create` - Create order from cart
- `GET /api/v1/orders/{id}` - Get order details
- `POST /api/v1/orders/{id}/payment` - Process payment

### Recommendations
- `GET /api/v1/recommendations/product/{id}` - Similar products
- `GET /api/v1/recommendations/user/{id}` - User recommendations
- `GET /api/v1/recommendations/me` - Personal recommendations

### Admin
- `GET /api/v1/admin/dashboard/stats` - Dashboard statistics
- `GET /api/v1/admin/products/low-stock` - Low stock products
- `GET /api/v1/admin/orders/all` - All orders
- `GET /api/v1/admin/analytics/sales-by-month` - Sales analytics

## 🔧 Configuration

### Environment Variables

Create a `.env` file with the following variables:

```env
# Database
DATABASE_URL=postgresql://user:password@localhost/ecommerce_db

# JWT
SECRET_KEY=your-secret-key-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Application
DEBUG=True
PROJECT_NAME=E-Commerce Platform

# ML
ML_MODEL_PATH=ml/models/
```

### Database Configuration

The application uses PostgreSQL by default. To use a different database:

1. Update `DATABASE_URL` in `.env`
2. Install the appropriate database driver
3. Update `requirements.txt` if needed

## 🤖 Recommendation Engine Details

### Content-Based Filtering
- Uses TF-IDF vectorization on product titles, descriptions, and tags
- Applies SVD for dimensionality reduction
- Calculates cosine similarity between products
- Recommends products with high similarity scores

### Collaborative Filtering
- Creates user-item matrix from purchase history
- Calculates user similarity using cosine similarity
- Recommends products liked by similar users
- Handles cold start problem gracefully

### Hybrid Approach
- Combines content-based and collaborative filtering
- Weighted combination (60% content, 40% collaborative)
- Provides more diverse and accurate recommendations
- Adapts to user behavior over time

## 🚀 Deployment Considerations

### Production Checklist
- [ ] Change `SECRET_KEY` to a secure random string
- [ ] Set `DEBUG=False`
- [ ] Configure proper CORS origins
- [ ] Set up SSL/HTTPS
- [ ] Configure production database
- [ ] Set up file storage for product images
- [ ] Configure logging and monitoring
- [ ] Set up backup strategy
- [ ] Configure rate limiting
- [ ] Set up error tracking

### Scaling Considerations
- Use Redis for session storage and caching
- Implement database connection pooling
- Use CDN for static assets
- Consider microservices architecture for large scale
- Implement horizontal scaling with load balancers

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- FastAPI team for the excellent framework
- Bootstrap team for the responsive CSS framework
- Scikit-learn team for the machine learning library
- All open-source contributors who made this project possible

## 📞 Support

If you have any questions or need help, please:
- Open an issue on GitHub
- Check the API documentation at `/docs`
- Review the test cases for usage examples

---

**Built with ❤️ using FastAPI, PostgreSQL, Bootstrap, and Scikit-learn**
