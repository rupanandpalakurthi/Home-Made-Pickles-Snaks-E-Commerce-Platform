from flask import Blueprint, request, jsonify, session
from database import get_table
import uuid
import datetime

subscriptions_bp = Blueprint('subscriptions', __name__)

@subscriptions_bp.route('/', methods=['POST'])
def create_subscription():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
        
    data = request.json
    product_id = data.get('product_id')
    plan = data.get('plan', 'Monthly') # 'Weekly', 'Monthly'
    
    if not product_id:
        return jsonify({'error': 'Product ID is required'}), 400
        
    products_table = get_table('Products')
    subscriptions_table = get_table('Subscriptions')
    
    # Check if product exists
    response = products_table.get_item(Key={'ProductID': product_id})
    product = response.get('Item')
    if not product:
         return jsonify({'error': 'Product not found'}), 404
         
    sub_id = str(uuid.uuid4())
    sub_record = {
        'SubscriptionID': sub_id,
        'UserID': session['user_id'],
        'ProductID': product_id,
        'ProductName': product['Name'],
        'Plan': plan,
        'Status': 'Active',
        'NextDelivery': (datetime.datetime.utcnow() + datetime.timedelta(days=30)).isoformat(),
        'CreatedAt': datetime.datetime.utcnow().isoformat()
    }
    
    try:
        subscriptions_table.put_item(Item=sub_record)
        return jsonify({'message': 'Subscription created successfully', 'subscription_id': sub_id}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@subscriptions_bp.route('/', methods=['GET'])
def get_user_subscriptions():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
        
    subscriptions_table = get_table('Subscriptions')
    try:
        # Requires GSI on UserID for production
        response = subscriptions_table.scan()
        user_subs = [s for s in response.get('Items', []) if s.get('UserID') == session['user_id']]
        
        return jsonify({'subscriptions': user_subs}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@subscriptions_bp.route('/<sub_id>/cancel', methods=['POST'])
def cancel_subscription(sub_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
        
    subscriptions_table = get_table('Subscriptions')
    try:
        # Fetch first to ensure it belongs to the user
        response = subscriptions_table.get_item(Key={'SubscriptionID': sub_id})
        sub = response.get('Item')
        
        if not sub or sub.get('UserID') != session['user_id']:
            return jsonify({'error': 'Subscription not found or unauthorized'}), 404
            
        subscriptions_table.update_item(
             Key={'SubscriptionID': sub_id},
             UpdateExpression="set #st = :s",
             ExpressionAttributeNames={'#st': 'Status'},
             ExpressionAttributeValues={':s': 'Cancelled'}
        )
        return jsonify({'message': 'Subscription cancelled'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
