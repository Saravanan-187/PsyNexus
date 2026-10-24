"""
Path: c:/Users/Saravanan/Downloads/PsyNexus/backend/routes/auth.py
Purpose: Implements the authentication system, password hashing (bcrypt), and JWT generation for secure sessions. Also provides a decorator `token_required` to protect other API routes.
"""
from flask import Blueprint, request, jsonify
import bcrypt
import jwt
import datetime
from functools import wraps

# Import configuration and database methods
from config.settings import Config
from database import create_user, get_user_by_email

# Initialize Blueprint
auth_bp = Blueprint('auth', __name__)

def token_required(f):
    """
    Decorator to protect routes. It verifies the JWT token present in the Authorization header.
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({'message': 'Token is missing!'}), 401
            
        try:
            # Expected format: 'Bearer <token>'
            if "Bearer " in token:
                token = token.split(" ")[1]
                
            data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=["HS256"])
            current_user_id = data['user_id']
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token has expired!'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'message': 'Token is invalid!'}), 401
            
        return f(current_user_id, *args, **kwargs)
    return decorated

@auth_bp.route('/register', methods=['POST'])
def register():
    """Handles user registration by hashing the password and saving to MongoDB."""
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password') or not data.get('name'):
        return jsonify({'message': 'Missing required fields: name, email, password'}), 400
        
    email = data['email']
    password = data['password']
    name = data['name']
    
    # Hash password using bcrypt
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), salt)
    
    # Save user to DB
    result = create_user(name, email, hashed_password)
    
    if result.get("status"):
        return jsonify({'message': 'User registered successfully', 'user_id': result['user_id']}), 201
    else:
        return jsonify({'message': result.get("error")}), 409

@auth_bp.route('/login', methods=['POST'])
def login():
    """Handles user login, verifies hashed password, and returns a JWT."""
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'message': 'Missing required fields: email, password'}), 400
        
    user = get_user_by_email(data['email'])
    
    if not user:
        return jsonify({'message': 'User not found'}), 404
        
    # Check password
    if bcrypt.checkpw(data['password'].encode('utf-8'), user['password']):
        # Generate JWT
        token = jwt.encode({
            'user_id': str(user['_id']),
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24) # 24 hours expiry
        }, Config.JWT_SECRET_KEY, algorithm="HS256")
        
        return jsonify({
            'message': 'Login successful',
            'token': token,
            'user': {
                'id': str(user['_id']),
                'name': user['name'],
                'email': user['email']
            }
        }), 200
        
    return jsonify({'message': 'Invalid credentials'}), 401

@auth_bp.route('/me', methods=['GET'])
@token_required
def get_current_user(current_user_id):
    """A sample protected route to test JWT authentication."""
    return jsonify({'message': 'Access granted', 'user_id': current_user_id}), 200
