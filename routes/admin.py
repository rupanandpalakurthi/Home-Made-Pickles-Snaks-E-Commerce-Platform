from flask import Blueprint, jsonify, request, session
from database import get_table

admin_bp = Blueprint('admin', __name__)

def is_admin():
    return session.get('role') == 'admin'

@admin_bp.route('/stats', methods=['GET'])
def get_stats():
    # Uncomment in production
    # if not is_admin():
    #    return jsonify({'error': 'Unauthorized'}), 403
        
    # Return count of orders, users, low stock items
    try:
        users_table = get_table('Users')
        products_table = get_table('Products')
        orders_table = get_table('Orders')
        
        users_count = users_table.scan(Select='COUNT').get('Count', 0)
        orders_resp = orders_table.scan()
        orders = orders_resp.get('Items', [])
        
        total_revenue = sum([float(o.get('TotalAmount', 0)) for o in orders])
        
        products_resp = products_table.scan()
        low_stock_items = [p for p in products_resp.get('Items', []) if p.get('Stock', 0) < 10]
        
        return jsonify({
            'users_count': users_count,
            'orders_count': len(orders),
            'total_revenue': total_revenue,
            'low_stock_count': len(low_stock_items)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/products/<product_id>/stock', methods=['PUT'])
def update_stock(product_id):
    # Uncomment in production
    # if not is_admin():
    #    return jsonify({'error': 'Unauthorized'}), 403
        
    data = request.json
    new_stock = data.get('stock')
    
    if new_stock is None:
        return jsonify({'error': 'No stock quantity provided'}), 400
        
    products_table = get_table('Products')
    try:
        products_table.update_item(
            Key={'ProductID': product_id},
            UpdateExpression="set Stock = :s",
            ExpressionAttributeValues={':s': int(new_stock)}
        )
        return jsonify({'message': 'Stock updated successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
