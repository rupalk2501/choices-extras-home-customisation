from functools import wraps
from flask import request, jsonify
import jwt
from config import SECRET_KEY
from models.user_model import users_collection




def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None

        if 'Authorization' in request.headers:
            token = request.headers['Authorization'].split(" ")[1]  # Extract Bearer token

        if not token:
            return jsonify({"error": "Token is missing!"}), 401

        try:
            print(f"🔍 Verifying Token: {token}")  # Debugging

            decoded_token = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            print(f" Token Decoded: {decoded_token}")  # Debugging

            current_user = users_collection.find_one({"email": decoded_token["sub"]}, {"_id": 1, "email": 1, "role": 1})

            if not current_user:
                return jsonify({"error": "User not found!"}), 401

            current_user["_id"] = str(current_user["_id"])
            return f(current_user, *args, **kwargs)

        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token has expired!"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Token is invalid!"}), 401

    return decorated