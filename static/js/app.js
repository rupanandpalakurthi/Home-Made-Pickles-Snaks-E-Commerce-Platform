const app = {
    cart: JSON.parse(localStorage.getItem('cart')) || [],

    init() {
        this.bindEvents();
        this.updateCartCount();
        this.renderCart();
    },

    bindEvents() {
        // Modals
        document.querySelectorAll('[data-modal]').forEach(el => {
            el.addEventListener('click', (e) => {
                e.preventDefault();
                const modalId = el.getAttribute('data-modal');
                document.getElementById(modalId).classList.add('active');
            });
        });

        document.querySelectorAll('.close-modal').forEach(el => {
            el.addEventListener('click', () => {
                el.closest('.modal').classList.remove('active');
            });
        });

        window.addEventListener('click', (e) => {
            if (e.target.classList.contains('modal')) {
                e.target.classList.remove('active');
            }
        });

        // Cart Sidebar
        const cartToggle = document.getElementById('cartToggle');
        if (cartToggle) {
            cartToggle.addEventListener('click', (e) => {
                e.preventDefault();
                document.getElementById('cartSidebar').classList.add('open');
            });
        }

        const closeCart = document.getElementById('closeCart');
        if (closeCart) {
            closeCart.addEventListener('click', () => {
                document.getElementById('cartSidebar').classList.remove('open');
            });
        }

        // Setup Auth Forms
        const registerForm = document.getElementById('registerForm');
        if (registerForm) {
            registerForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                const formData = new FormData(registerForm);
                const data = Object.fromEntries(formData.entries());

                try {
                    const res = await fetch('/auth/register', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(data)
                    });
                    const result = await res.json();
                    if (res.ok) {
                        this.showToast('Registration successful! Welcome.', 'success');
                        setTimeout(() => window.location.reload(), 1000);
                    } else {
                        this.showToast(result.error, 'error');
                    }
                } catch (err) {
                    this.showToast('Network error', 'error');
                }
            });
        }

        const loginForm = document.getElementById('loginForm');
        if (loginForm) {
            loginForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                const formData = new FormData(loginForm);
                const data = Object.fromEntries(formData.entries());

                try {
                    const res = await fetch('/auth/login', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(data)
                    });
                    const result = await res.json();
                    if (res.ok) {
                        this.showToast('Login successful!', 'success');
                        setTimeout(() => window.location.reload(), 1000);
                    } else {
                        this.showToast(result.error, 'error');
                    }
                } catch (err) {
                    this.showToast('Network error', 'error');
                }
            });
        }
    },

    addToCart(product) {
        const existing = this.cart.find(i => i.ProductID === product.ProductID);
        if (existing) {
            existing.Quantity += 1;
        } else {
            this.cart.push({ ...product, Quantity: 1 });
        }
        this.saveCart();
        this.showToast(`Added ${product.Name} to cart`);
        document.getElementById('cartSidebar').classList.add('open');
    },

    removeFromCart(productId) {
        this.cart = this.cart.filter(i => i.ProductID !== productId);
        this.saveCart();
    },

    saveCart() {
        localStorage.setItem('cart', JSON.stringify(this.cart));
        this.updateCartCount();
        this.renderCart();
    },

    updateCartCount() {
        const count = this.cart.reduce((sum, item) => sum + parseInt(item.Quantity || 1, 10), 0);
        const cartCountEl = document.querySelector('.cart-count');
        if (cartCountEl) cartCountEl.textContent = count;
    },

    renderCart() {
        const cartBody = document.getElementById('cartBody');
        const cartTotal = document.getElementById('cartTotal');
        if (!cartBody) return;

        if (this.cart.length === 0) {
            cartBody.innerHTML = '<p style="text-align:center; color: var(--text-muted); margin-top:2rem;">Your cart is empty.</p>';
            if (cartTotal) cartTotal.textContent = '₹0';
            return;
        }

        let html = '';
        let total = 0;
        this.cart.forEach(item => {
            const qty = parseInt(item.Quantity || 1, 10);
            total += item.Price * qty;
            html += `
                <div class="cart-item">
                    <img src="${item.ImageURL || 'https://via.placeholder.com/60'}" alt="${item.Name}" onerror="this.onerror=null; this.src='https://via.placeholder.com/60';">
                    <div class="cart-item-details" style="flex:1;">
                        <h4>${item.Name}</h4>
                        <p style="color:var(--primary); font-weight:600;">₹${item.Price} x ${qty}</p>
                    </div>
                    <button class="btn" style="padding:0; color:var(--accent); background:transparent;" onclick="app.removeFromCart('${item.ProductID}')">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            `;
        });
        cartBody.innerHTML = html;
        if (cartTotal) cartTotal.textContent = `₹${total}`;
    },

    async checkout() {
        if (this.cart.length === 0) return this.showToast('Cart is empty', 'error');

        try {
            const res = await fetch('/api/orders/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ cart: this.cart })
            });
            const result = await res.json();

            if (res.ok) {
                this.cart = [];
                this.saveCart();
                this.showToast('Order placed successfully!', 'success');
                document.getElementById('cartSidebar').classList.remove('open');
                setTimeout(() => window.location.href = '/dashboard', 1500);
            } else {
                if (res.status === 401) {
                    this.showToast('Please login to checkout', 'error');
                    document.getElementById('cartSidebar').classList.remove('open');
                    document.getElementById('loginModal').classList.add('active');
                } else {
                    this.showToast(result.error || 'Failed to place order', 'error');
                }
            }
        } catch (err) {
            this.showToast('Network error', 'error');
        }
    },

    async logout() {
        await fetch('/auth/logout', { method: 'POST' });
        window.location.href = '/';
    },

    showToast(message, type = 'success') {
        let container = document.getElementById('toast-container');
        if (!container) {
            container = document.createElement('div');
            container.id = 'toast-container';
            document.body.appendChild(container);
        }

        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.innerHTML = `<i class="fas ${type === 'success' ? 'fa-check-circle' : 'fa-exclamation-circle'}"></i> <span>${message}</span>`;
        container.appendChild(toast);

        setTimeout(() => {
            toast.style.animation = 'slideOut 0.3s forwards';
            setTimeout(() => toast.remove(), 300);
        }, 3000);
    }
};

document.addEventListener('DOMContentLoaded', () => {
    app.init();
});
