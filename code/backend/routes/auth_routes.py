from flask import Blueprint, request, jsonify                     # Flask tools
from flask_bcrypt import check_password_hash                     # To verify hashed passwords
from flask_jwt_extended import (                                 # JWT management tools
    create_access_token, jwt_required, get_jwt_identity
)
from models.user_model import create_user, find_user_by_email    # Custom user model functions
from datetime import timedelta

# Create a Flask Blueprint for auth-related routes
auth_bp = Blueprint('auth', __name__)

# Allowed roles that map user input (in lowercase) to stored values
VALID_ROLES = {
    "buyer": "Home Buyer",
    "developer": "Developer",
    "supplier": "Supplier",
}


# User Registration Route (Signup)
@auth_bp.route("/signup", methods=["POST"])
def signup():
    try:
        data = request.get_json()
        name = data.get("name")
        email = data.get("email")
        password = data.get("password")
        role = data.get("role").lower()

        print(f" Signup Request: {data}")  # Debug log

        # Validate role
        if role not in VALID_ROLES:
            return jsonify({
                "error": f"Invalid role '{role}'. Allowed roles: {list(VALID_ROLES.keys())}"
            }), 400

        # Convert role to formatted version for DB
        role = VALID_ROLES[role]

        # Check if user already exists
        if find_user_by_email(email):
            return jsonify({"error": "User already exists"}), 400

        # Create the user in the DB
        user = create_user(name, email, password, role)

        if user:
            return jsonify({
                "message": "User created successfully",
                "user": {
                    "name": user["name"],
                    "email": user["email"],
                    "role": user["role"]
                }
            }), 201
        else:
            return jsonify({"error": "User creation failed"}), 500

    except Exception as e:
        print(f"Signup Error: {e}")
        return jsonify({"error": "Server error"}), 500


# User Login Route
@auth_bp.route("/login", methods=["POST"])
def login():
    try:
        data = request.get_json()
        email = data.get("email")
        password = data.get("password")

        user = find_user_by_email(email)
        if not user:
            return jsonify({"error": "Invalid credentials"}), 401

        # Check password using bcrypt
        if not check_password_hash(user["password"], password):
            return jsonify({"error": "Invalid credentials"}), 401

        # Capitalize role for display
        role = user["role"].capitalize()

        # Generate JWT token with user identity and role
        access_token = create_access_token(
            identity=user["email"],               # Identity will be email
            additional_claims={"role": user["role"]}  # Extra data in token
        )

        return jsonify({
            "message": "Login successful",
            "token": access_token,
            "user": {
                "name": user["name"],
                "email": user["email"],
                "role": user["role"]
            }
        }), 200

    except Exception as e:
        print(f"Login Error: {e}")
        return jsonify({"error": "Server error"}), 500


# Get Logged-in User's Identity (Protected Route)
@auth_bp.route("/user", methods=["GET"])
@jwt_required()  # Requires a valid JWT token in the request header
def get_user():
    user_identity = get_jwt_identity()  # Retrieves the identity (email) from token

    return jsonify({
        "name": user_identity["name"],
        "email": user_identity["email"],
        "role": user_identity["role"]
    }), 200
