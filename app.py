from flask import Flask, render_template, session
from config import config

app = Flask(__name__)
app.config.from_object(config)

# Import routes
from routes.auth import auth_bp
from routes.products import products_bp
from routes.orders import orders_bp
from routes.subscriptions import subscriptions_bp
from routes.admin import admin_bp

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(products_bp, url_prefix='/api/products')
app.register_blueprint(orders_bp, url_prefix='/api/orders')
app.register_blueprint(subscriptions_bp, url_prefix='/api/subscriptions')
app.register_blueprint(admin_bp, url_prefix='/admin')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/shop')
def shop():
    return render_template('shop.html')

@app.route('/product/<product_id>')
def product_details(product_id):
    return render_template('product.html', product_id=product_id)

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return render_template('index.html') # Should redirect to login ideally
    return render_template('dashboard.html')

# Inject user into all templates automatically
@app.context_processor
def inject_user():
    user = None
    if 'user_id' in session:
        user = {
            'id': session['user_id'],
            'name': session.get('user_name', 'User'),
            'role': session.get('role', 'user')
        }
    return dict(current_user=user)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')
