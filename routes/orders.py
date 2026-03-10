from flask import Blueprint, request, jsonify, session
from database import get_table
import uuid
import datetime

orders_bp = Blueprint('orders', __name__)

@orders_bp.route('/', methods=['POST'])
def place_order():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    cart = data.get('cart', []) # Expecting list of {ProductID, Quantity}
    
    if not cart:
        return jsonify({'error': 'Cart is empty'}), 400
        
    products_table = get_table('Products')
    orders_table = get_table('Orders')
    
    order_items = []
    total_price = 0
    
    # Check inventory and calculate total
    for item in cart:
        product_id = item.get('ProductID')
        if not product_id:
            return jsonify({'error': 'Invalid cart item: missing ProductID'}), 400
            
        qty = item.get('Quantity', 1)
        
        response = products_table.get_item(Key={'ProductID': product_id})
        product = response.get('Item')
        
        if not product:
            return jsonify({'error': f'Product {product_id} not found'}), 404
            
        if product['Stock'] < qty:
            return jsonify({'error': f"Insufficient stock for {product['Name']}. Only {product['Stock']} left."}), 400
            
        total_price += product['Price'] * qty
        order_items.append({
            'ProductID': product_id,
            'Name': product['Name'],
            'Quantity': qty,
            'Price': product['Price']
        })

    # Deduct stock and Create Order Transactional (Mocked transaction via sequential updates)
    try:
        # We process stocks sequentially. In a high concurrency environment, DynamoDB TransactWriteItems should be used.
        for item in cart:
             products_table.update_item(
                Key={'ProductID': item['ProductID']},
                UpdateExpression="set Stock = Stock - :q",
                ConditionExpression="Stock >= :q",
                ExpressionAttributeValues={':q': item['Quantity']}
             )
    except Exception as e:
        return jsonify({'error': 'Failed to update inventory, transaction aborted.', 'details': str(e)}), 500
        
    order_id = str(uuid.uuid4())
    order_record = {
        'OrderID': order_id,
        'UserID': session['user_id'],
        'Items': order_items,
        'TotalAmount': total_price,
        'Status': 'Confirmed',
        'CreatedAt': datetime.datetime.utcnow().isoformat()
    }
    
    try:
        orders_table.put_item(Item=order_record)
        
        # Mocking SNS Notification
        print(f"[SNS MOCK] Publishing message: Order {order_id} placed successfully by {session['user_name']}.")
        
        return jsonify({'message': 'Order placed successfully', 'order_id': order_id}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@orders_bp.route('/', methods=['GET'])
def get_user_orders():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
        
    orders_table = get_table('Orders')
    try:
        # Requires GSI on UserID for production
        response = orders_table.scan()
        user_orders = [o for o in response.get('Items', []) if o.get('UserID') == session['user_id']]
        
        return jsonify({'orders': user_orders}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
