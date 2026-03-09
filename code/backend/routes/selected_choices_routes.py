from flask import Blueprint, request, jsonify 
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.selected_choices_model import get_buyer_choices, reserve_house, save_buyer_choices
from middleware.role_required import role_required
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime

# Create the Blueprint for selected_choices routes
selected_choices_bp = Blueprint('selected_choices', __name__)

# Connect to MongoDB and get relevant collections
client = MongoClient("mongodb://localhost:27017/")
db = client["home_choices_platform"]
selected_choices_collection = db["selected_choices"]
houses_collection = db["houses"]
notifications_collection = db["notifications"]


# Route to get the buyer's currently reserved house

@selected_choices_bp.route("/my-selected-house", methods=["GET"])
@jwt_required()
def get_selected_house():
    try:
        email = get_jwt_identity()
        selection = selected_choices_collection.find_one({"email": email})
        if not selection:
            return jsonify({"message": "No house selected yet"}), 404

        house_id = selection.get("house_id")
        if not house_id:
            return jsonify({"error": "Invalid house selection"}), 400

        house = houses_collection.find_one({"_id": ObjectId(house_id)})
        if not house:
            return jsonify({"error": "House not found"}), 404

        house["_id"] = str(house["_id"])
        return jsonify({"message": "Selected house found", "house": house}), 200

    except Exception as e:
        print(f" Error fetching selected house: {e}")
        return jsonify({"error": "Internal server error"}), 500

# Developer-only route to view all reserved houses
@selected_choices_bp.route("/reserved-houses", methods=["GET"])
@jwt_required()
@role_required(["Developer"])
def get_reserved_houses():
    try:
        reserved_houses = selected_choices_collection.find({})
        results = {}

        for selection in reserved_houses:
            house_id = selection.get("house_id")
            buyer_email = selection.get("email")

            try:
                house_id_obj = ObjectId(house_id) if ObjectId.is_valid(house_id) else None
            except:
                continue

            if not house_id_obj:
                continue

            house = houses_collection.find_one({"_id": house_id_obj})
            if house:
                house["_id"] = str(house["_id"])
                house_key = f"{house['_id']}_{buyer_email}"
                if house_key not in results:
                    results[house_key] = {"house": house, "buyer_email": buyer_email}

        if not results:
            return jsonify({"message": "No reserved houses found"}), 404

        return jsonify({"message": "Reserved houses found", "reserved_houses": list(results.values())}), 200

    except Exception as e:
        print(f" Error fetching reserved houses: {e}")
        return jsonify({"error": "Internal server error"}), 500


# Route to get all choices/customizations made by current buyer
@selected_choices_bp.route("/my-selections", methods=["GET"])
@jwt_required()
def get_my_choices():
    try:
        email = get_jwt_identity()
        selections = get_buyer_choices(email)
        return jsonify({"selections": selections}), 200
    except Exception as e:
        print(f" Error fetching buyer choices: {e}")
        return jsonify({"error": "Internal server error"}), 500

# Route to get current user's customization along with house details
@selected_choices_bp.route("/my-customization", methods=["GET"])
@jwt_required()
def get_my_customization():
    email = get_jwt_identity()
    customization = selected_choices_collection.find_one({"email": email})

    if not customization:
        return jsonify({"message": "No customization found"}), 404

    customization["_id"] = str(customization["_id"])
    house_id = customization.get("house_id")
    house = houses_collection.find_one({"_id": ObjectId(house_id)})
    if house:
        house["_id"] = str(house["_id"])
        customization["house"] = house

    return jsonify({"customization": customization}), 200


@selected_choices_bp.route("/save-customization", methods=["POST"])
@jwt_required()
def save_customization():
    try:
        email = get_jwt_identity()
        data = request.get_json()

        house_id = data.get("house_id")
        selected_standard = data.get("selected_standard", [])
        selected_extras = data.get("selected_extras", {})

        if not house_id:
            return jsonify({"error": "House ID is required"}), 400

        custom_color_hex = data.get("custom_color_value")
        for key, val in selected_extras.items():
            if isinstance(val, dict) and (
                "Custom Colour" in key or "Custom Colour" in val.get("category", "")
            ):
                if custom_color_hex:
                    val["hex"] = custom_color_hex

        result = save_buyer_choices(email, house_id, selected_standard, selected_extras)

        if "error" in result:
            return jsonify(result), 400

        return jsonify(result), 200

    except Exception as e:
        print(f"Error saving customization: {e}")
        return jsonify({"error": "Internal server error"}), 500