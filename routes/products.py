from flask import Blueprint, jsonify, request
from database import get_table

products_bp = Blueprint('products', __name__)

@products_bp.route('/', methods=['GET'])
def get_products():
    category = request.args.get('category')
    limit = int(request.args.get('limit', 50))
    
    products_table = get_table('Products')
    try:
        response = products_table.scan(Limit=limit)
        items = response.get('Items', [])
        
        if category:
            cat_lower = category.lower().strip()
            # Handle potential typo 'pickels'
            if cat_lower == 'pickles':
                accepted_cats = ['pickles', 'pickels']
            elif cat_lower == 'pickels':
                accepted_cats = ['pickles', 'pickels']
            else:
                accepted_cats = [cat_lower]
                
            filtered_items = []
            for item in items:
                item_cat = item.get('Category')
                if item_cat:
                    if item_cat.lower().strip() in accepted_cats:
                        filtered_items.append(item)
            items = filtered_items
            
        return jsonify({'products': items}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@products_bp.route('/<product_id>', methods=['GET'])
def get_product(product_id):
    products_table = get_table('Products')
    try:
        response = products_table.get_item(Key={'ProductID': product_id})
        item = response.get('Item')
        if not item:
            return jsonify({'error': 'Product not found'}), 404
        return jsonify({'product': item}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@products_bp.route('/recommendations', methods=['GET'])
def get_recommendations():
    # Placeholder for a personalized recommendation engine.
    # We will randomly select 3 items for simplicity, mimicking recommendations based on purchase history.
    import random
    products_table = get_table('Products')
    try:
        response = products_table.scan(Limit=20)
        items = response.get('Items', [])
        random.shuffle(items)
        recommendations = items[:3]
        return jsonify({'recommendations': recommendations}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
