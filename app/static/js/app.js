// Main JavaScript file for E-Commerce Platform

// Global variables
let currentUser = null;
let cartCount = 0;

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

// Initialize the application
function initializeApp() {
    checkAuthStatus();
    updateCartCount();
    setupEventListeners();
}

// Check authentication status
function checkAuthStatus() {
    const token = localStorage.getItem('access_token');
    
    if (token) {
        // Verify token is still valid
        fetch('/api/v1/auth/me', {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        })
        .then(response => {
            if (response.ok) {
                return response.json();
            } else {
                throw new Error('Invalid token');
            }
        })
        .then(user => {
            currentUser = user;
            showUserMenu(user);
        })
        .catch(error => {
            console.error('Auth check failed:', error);
            logout();
        });
    } else {
        showGuestMenu();
    }
}

// Show user menu
function showUserMenu(user) {
    const userMenu = document.getElementById('user-menu');
    const authMenu = document.getElementById('auth-menu');
    const adminMenu = document.getElementById('admin-menu');
    const userName = document.getElementById('user-name');
    
    if (userMenu && authMenu) {
        userMenu.style.display = 'block';
        authMenu.style.display = 'none';
        userName.textContent = user.username;
        
        // Show admin menu if user is admin
        if (user.role === 'admin' && adminMenu) {
            adminMenu.style.display = 'block';
        }
    }
}

// Show guest menu
function showGuestMenu() {
    const userMenu = document.getElementById('user-menu');
    const authMenu = document.getElementById('auth-menu');
    const adminMenu = document.getElementById('admin-menu');
    
    if (userMenu && authMenu) {
        userMenu.style.display = 'none';
        authMenu.style.display = 'block';
        if (adminMenu) {
            adminMenu.style.display = 'none';
        }
    }
}

// Update cart count
async function updateCartCount() {
    const token = localStorage.getItem('access_token');
    if (!token) return;
    
    try {
        const response = await fetch('/api/v1/cart/', {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            const cartData = await response.json();
            cartCount = cartData.total_items;
            updateCartCountDisplay();
        }
    } catch (error) {
        console.error('Error updating cart count:', error);
    }
}

// Update cart count display
function updateCartCountDisplay() {
    const cartCountElement = document.getElementById('cart-count');
    if (cartCountElement) {
        cartCountElement.textContent = cartCount;
        cartCountElement.style.display = cartCount > 0 ? 'inline' : 'none';
    }
}

// Setup event listeners
function setupEventListeners() {
    // Add to cart buttons
    document.addEventListener('click', function(e) {
        if (e.target.matches('[onclick*="addToCart"]') || e.target.closest('[onclick*="addToCart"]')) {
            e.preventDefault();
            const productId = extractProductIdFromOnclick(e.target);
            if (productId) {
                addToCart(productId);
            }
        }
    });
}

// Extract product ID from onclick attribute
function extractProductIdFromOnclick(element) {
    const onclickAttr = element.getAttribute('onclick') || element.closest('[onclick]')?.getAttribute('onclick');
    if (onclickAttr) {
        const match = onclickAttr.match(/addToCart\((\d+)\)/);
        return match ? parseInt(match[1]) : null;
    }
    return null;
}

// Add product to cart
async function addToCart(productId, quantity = 1) {
    const token = localStorage.getItem('access_token');
    if (!token) {
        showNotification('Please login to add items to cart', 'warning');
        return;
    }
    
    try {
        const response = await fetch('/api/v1/cart/add', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({
                product_id: productId,
                quantity: quantity
            })
        });
        
        if (response.ok) {
            showNotification('Product added to cart successfully!', 'success');
            updateCartCount();
        } else {
            const errorData = await response.json();
            showNotification(errorData.detail || 'Failed to add product to cart', 'error');
        }
    } catch (error) {
        console.error('Error adding to cart:', error);
        showNotification('Network error. Please try again.', 'error');
    }
}

// Logout function
function logout() {
    localStorage.removeItem('access_token');
    currentUser = null;
    cartCount = 0;
    showGuestMenu();
    updateCartCountDisplay();
    
    // Redirect to home page
    if (window.location.pathname !== '/') {
        window.location.href = '/';
    } else {
        // Reload page to update UI
        window.location.reload();
    }
}

// Show notification
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `alert alert-${type === 'error' ? 'danger' : type} alert-dismissible fade show position-fixed`;
    notification.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Add to page
    document.body.appendChild(notification);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 5000);
}

// Utility function to format currency
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

// Utility function to format date
function formatDate(dateString) {
    return new Date(dateString).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

// Utility function to debounce function calls
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Utility function to throttle function calls
function throttle(func, limit) {
    let inThrottle;
    return function() {
        const args = arguments;
        const context = this;
        if (!inThrottle) {
            func.apply(context, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

// API helper functions
const api = {
    // GET request
    async get(url, options = {}) {
        const token = localStorage.getItem('access_token');
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };
        
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }
        
        const response = await fetch(url, {
            method: 'GET',
            headers,
            ...options
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return response.json();
    },
    
    // POST request
    async post(url, data = {}, options = {}) {
        const token = localStorage.getItem('access_token');
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };
        
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }
        
        const response = await fetch(url, {
            method: 'POST',
            headers,
            body: JSON.stringify(data),
            ...options
        });
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
        }
        
        return response.json();
    },
    
    // PUT request
    async put(url, data = {}, options = {}) {
        const token = localStorage.getItem('access_token');
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };
        
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }
        
        const response = await fetch(url, {
            method: 'PUT',
            headers,
            body: JSON.stringify(data),
            ...options
        });
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
        }
        
        return response.json();
    },
    
    // DELETE request
    async delete(url, options = {}) {
        const token = localStorage.getItem('access_token');
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };
        
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }
        
        const response = await fetch(url, {
            method: 'DELETE',
            headers,
            ...options
        });
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
        }
        
        return response.json();
    }
};

// Export functions for global use
window.addToCart = addToCart;
window.logout = logout;
window.showNotification = showNotification;
window.api = api;
