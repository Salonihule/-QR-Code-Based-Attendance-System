"""
Authentication Module
Handles user authentication and token generation
"""

import jwt
import os
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify
from models import Teacher, Student, Admin

SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')


# ==================== AUTHENTICATION FUNCTIONS ====================

def authenticate_teacher(email, password):
    """
    Authenticate a teacher
    Args:
        email (str): Teacher's email
        password (str): Teacher's password
    Returns:
        Teacher object if credentials valid, None otherwise
    """
    teacher = Teacher.query.filter_by(email=email).first()
    if teacher and teacher.check_password(password):
        return teacher
    return None


def authenticate_student(email, password):
    """
    Authenticate a student using email (or enrollment id) and password.
    The frontend always sends an email and password, so this method
    attempts to locate the student record by the given identifier and
    verify the password hash.

    Args:
        email (str): Student's email or enrollment ID
        password (str): Student's password
    Returns:
        Student object if credentials valid, None otherwise
    """
    # locate student by email or enrollment id depending on value
    if '@' in email:
        student = Student.query.filter_by(email=email).first()
    else:
        # treat as enrollment id when no at-sign present
        student = Student.query.filter_by(enrollment_id=email).first()

    if student and student.check_password(password):
        return student
    return None


def authenticate_admin(email, password):
    """
    Authenticate an admin
    Args:
        email (str): Admin's email
        password (str): Admin's password
    Returns:
        Admin object if credentials valid, None otherwise
    """
    admin = Admin.query.filter_by(email=email).first()
    if admin and admin.check_password(password):
        return admin
    return None


# ==================== TOKEN FUNCTIONS ====================

def generate_token(user_id, role, expires_in=86400):
    """
    Generate JWT token
    Args:
        user_id (int): User ID
        role (str): User role ('teacher', 'student', 'admin')
        expires_in (int): Token expiration time in seconds (default: 24 hours)
    Returns:
        str: Encoded JWT token
    """
    payload = {
        'user_id': user_id,
        'role': role,
        'exp': datetime.utcnow() + timedelta(seconds=expires_in),
        'iat': datetime.utcnow()
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm='HS256')
    return token


def decode_token(token):
    """
    Decode and verify JWT token
    Args:
        token (str): JWT token
    Returns:
        dict: Decoded payload if valid, None otherwise
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


# ==================== TOKEN VERIFICATION DECORATOR ====================

def token_required(f):
    """
    Decorator to verify JWT token in request headers
    Expects: Authorization: Bearer <token>
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Get token from Authorization header
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split()[1]
            except IndexError:
                return jsonify({'success': False, 'message': 'Invalid token format'}), 401
        
        if not token:
            return jsonify({'success': False, 'message': 'Token is missing'}), 401
        
        payload = decode_token(token)
        if not payload:
            return jsonify({'success': False, 'message': 'Invalid or expired token'}), 401
        
        # Add user info to request context
        request.user_id = payload['user_id']
        request.user_role = payload['role']
        
        return f(*args, **kwargs)
    
    return decorated


# ==================== ROLE VERIFICATION DECORATOR ====================

def role_required(required_roles):
    """
    Decorator to verify user role
    Args:
        required_roles (str or list): Required role(s)
    """
    def decorator(f):
        @wraps(f)
        @token_required
        def decorated(*args, **kwargs):
            # Convert to list if string
            if isinstance(required_roles, str):
                required_roles_list = [required_roles]
            else:
                required_roles_list = required_roles
            
            if request.user_role not in required_roles_list:
                return jsonify({'success': False, 'message': 'Insufficient permissions'}), 403
            
            return f(*args, **kwargs)
        
        return decorated
    
    return decorator