from flask import Blueprint, request, jsonify, session
from database import get_table
import uuid
import bcrypt

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.json
    if not data or not data.get('email') or not data.get('password') or not data.get('name'):
        return jsonify({'error': 'Missing required fields'}), 400

    users_table = get_table('Users')
    # Simple check for existing user (in production, use a GSI on Email)
    try:
        response = users_table.scan()
        for user in response.get('Items', []):
           if user.get('Email') == data['email']:
               return jsonify({'error': 'Email already exists'}), 409
    except Exception as e:
        return jsonify({'error': str(e)}), 500

    user_id = str(uuid.uuid4())
    hashed_pw = bcrypt.hashpw(data['password'].encode('utf-8'), bcrypt.gensalt())

    user_item = {
        'UserID': user_id,
        'Name': data['name'],
        'Email': data['email'],
        'Password': hashed_pw.decode('utf-8'),
        'Role': 'user'
    }

    try:
        users_table.put_item(Item=user_item)
        session['user_id'] = user_id
        session['user_name'] = data['name']
        session['role'] = 'user'
        return jsonify({'message': 'Registered successfully', 'user': {'name': data['name'], 'role': 'user'}}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Missing email or password'}), 400

    users_table = get_table('Users')
    try:
        # In production this requires a GSI on the Email attribute to avoid scanning!
        # For simplicity in this demo, scanning is used. 
        response = users_table.scan()
        
        for user in response.get('Items', []):
            if user.get('Email') == data['email']:
                if bcrypt.checkpw(data['password'].encode('utf-8'), user['Password'].encode('utf-8')):
                    session['user_id'] = user['UserID']
                    session['user_name'] = user['Name']
                    session['role'] = user.get('Role', 'user')
                    return jsonify({'message': 'Login successful', 'user': {'name': user['Name'], 'role': user.get('Role', 'user')}}), 200
                else:
                    return jsonify({'error': 'Invalid credentials'}), 401

        return jsonify({'error': 'Invalid credentials'}), 401

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message': 'Logged out successfully'}), 200


@auth_bp.route('/me', methods=['GET'])
def get_me():
    if 'user_id' in session:
        return jsonify({
            'user': {
                'id': session['user_id'],
                'name': session['user_name'],
                'role': session.get('role', 'user')
            }
        }), 200
    return jsonify({'error': 'Not authenticated'}), 401
