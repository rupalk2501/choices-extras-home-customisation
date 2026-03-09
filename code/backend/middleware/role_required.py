from flask import jsonify
from flask_jwt_extended import get_jwt_identity,  get_jwt 
from functools import wraps
from models.user_model import find_user_by_email

# Decorator to enforce role-based access
def role_required(allowed_roles):
    def decorator(fn):
        def wrapper(*args, **kwargs):
            user_email = get_jwt_identity()  #  Extract email
            claims = get_jwt()  #  Get role from JWT claims

            if "role" not in claims:
                print(" Role is missing from JWT claims!")
                return jsonify({"error": "Unauthorized access - No role found in token"}), 403

            user_role = claims["role"]
            print(f" Extracted Role from JWT: {user_role}")  #  Print extracted role
            print(f" Allowed Roles: {allowed_roles}")  #  Print expected roles

            if user_role not in allowed_roles:
                print(f" Access Denied! Expected {allowed_roles}, got {user_role}")  #  Debug message
                return jsonify({"error": f"Access denied. You need one of these roles: {allowed_roles}"}), 403

            return fn(*args, **kwargs)
        return wrapper
    return decorator
