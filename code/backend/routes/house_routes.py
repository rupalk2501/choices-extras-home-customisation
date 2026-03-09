from flask import Blueprint, request, jsonify, render_template
from flask_jwt_extended import jwt_required
from middleware.role_required import role_required          # Custom decorator for role-based access
from models.house_model import houses_collection, add_house
import os
from middleware.auth_middleware import token_required       # Custom JWT token verification
from bson import ObjectId
import requests
import uuid
import json
from datetime import datetime




# Create a blueprint for all house-related routes
house_bp = Blueprint('house', __name__)

# Folder to store uploaded house images
UPLOAD_FOLDER = os.path.join("static", "house_images")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

# Make sure upload folder exists
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Check if file has a valid image extension
def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

# Geolocation helper using pin code and OpenStreetMap
def get_coords_from_pin(pin):
    url = f"https://nominatim.openstreetmap.org/search?postalcode={pin}&country=UK&format=json"
    res = requests.get(url, headers={"User-Agent": "home-platform"})
    data = res.json()
    if data:
        return float(data[0]["lat"]), float(data[0]["lon"])
    return None, None

# Route: Developer adds a new house
@house_bp.route("/add", methods=["POST"])
@jwt_required()
@role_required(["Developer"])
def add_new_house():
    if "images" not in request.files or "layout_image" not in request.files:
        return jsonify({"error": "At least one house image and layout image are required"}), 400

    # Save multiple house images
    house_images = request.files.getlist("images")
    image_urls = []

    for image in house_images:
        if image and allowed_file(image.filename):
            ext = os.path.splitext(image.filename)[1]
            filename = f"{uuid.uuid4().hex}{ext}"
            image.save(os.path.join(UPLOAD_FOLDER, filename))
            image_urls.append(f"/static/house_images/{filename}")
        else:
            return jsonify({"error": f"Invalid image format: {image.filename}"}), 400

    # Save layout image
    layout_image = request.files["layout_image"]
    if layout_image and allowed_file(layout_image.filename):
        layout_ext = os.path.splitext(layout_image.filename)[1]
        layout_filename = f"{uuid.uuid4().hex}{layout_ext}"
        layout_image.save(os.path.join(UPLOAD_FOLDER, layout_filename))
        layout_url = f"/static/house_images/{layout_filename}"
    else:
        return jsonify({"error": "Invalid layout image format"}), 400

    # Extract house details from form
    name = request.form.get("name")
    location = request.form.get("location")
    base_price = request.form.get("base_price")
    layout = request.form.get("layout")
    description = request.form.get("description")
    postcode = request.form.get("postcode")

    if not postcode:
        return jsonify({"error": "Pin code is required"}), 400

    # Get latitude & longitude from postcode
    latitude, longitude = get_coords_from_pin(postcode)
    if not latitude or not longitude:
        return jsonify({"error": "Invalid or unrecognized pin code."}), 400

    # Convert base price to number
    try:
        base_price = float(base_price)
    except (TypeError, ValueError):
        return jsonify({"error": "Base price must be a valid number."}), 400

    # Other optional fields
    bedrooms = request.form.get("bedrooms")
    bathrooms = request.form.get("bathrooms")
    area = request.form.get("area")
    parking = request.form.get("parking", "No")
    garden_balcony = request.form.get("garden_balcony", "None")
    room_config_raw = request.form.get("room_config")
    room_config = json.loads(room_config_raw) if room_config_raw else []

    # Save the house using model function
    house = add_house(
        name, location, base_price, layout, description,
        image_urls, layout_url, postcode, latitude, longitude,
        bedrooms, bathrooms, area, parking, garden_balcony,
        room_config
    )

    return jsonify({"message": "House added successfully!", "house": house}), 201


# Route: Buyer or Developer views houses=
@house_bp.route("/view", methods=["GET"])
@token_required
def view_houses(current_user):
    try:
        user_role = current_user.get("role", "").lower()

        # Developers see all; buyers see only available houses
        query = {} if user_role == "developer" else {"status": {"$ne": "reserved"}}

        houses = list(houses_collection.find(query))
        for house in houses:
            house["_id"] = str(house["_id"])
        return jsonify({"houses": houses}), 200
    except Exception as e:
        return jsonify({"error": "Failed to fetch houses"}), 500


# Route: Filter houses using search criteria
@house_bp.route('/filter', methods=['POST'])
@jwt_required()
def filter_houses():
    try:
        filters = request.get_json()

        # Convert values to integers where needed
        for key in ["min_price", "max_price", "min_bedrooms", "max_bedrooms"]:
            if key in filters:
                try:
                    filters[key] = int(filters[key])
                except ValueError:
                    pass

        from models.house_model import find_houses
        houses = find_houses(filters)
        return jsonify({"houses": houses}), 200

    except Exception as e:
        return jsonify({"error": "Filtering failed"}), 500



# API Route: Reserve a house
@house_bp.route("/api/houses/reserve", methods=["POST"])
@token_required
def reserve_house(current_user):
    try:
        data = request.get_json()
        house_id = data.get("house_id")
        email = current_user.get("email") or current_user.get("sub")

        if not house_id:
            return jsonify({"error": "House ID is required."}), 400

        # Check if this user already reserved a house
        existing = houses_collection.find_one({"reserved_by": email})
        if existing:
            return jsonify({"error": "You have already reserved a house."}), 400

        # Check if the house exists
        house = houses_collection.find_one({"_id": ObjectId(house_id)})
        if not house:
            return jsonify({"error": "House not found."}), 404

        # Update house reservation status
        update_result = houses_collection.update_one(
            {"_id": ObjectId(house_id)},
            {"$set": {"status": "reserved", "reserved_by": email}}
        )

        if update_result.modified_count == 0:
            return jsonify({"error": "Reservation failed or house already reserved."}), 400

        return jsonify({"message": "House reserved successfully!"}), 200

    except Exception as e:
        print("Reservation error:", e)
        return jsonify({"error": "Internal server error"}), 500




# Route: Get specific house by its ID
@house_bp.route('/view/<house_id>', methods=['GET'])
@jwt_required()
def get_house_by_id(house_id):
    house = houses_collection.find_one({"_id": ObjectId(house_id)})

    if house:
        house['_id'] = str(house['_id'])
        return jsonify(house)
    return jsonify({"message": "House not found"}), 404


# Route: Get the current user's reserved house
@house_bp.route("/selected-choices/my-selected-house", methods=["GET"])
@token_required
def get_my_reserved_house(current_user):
    email = current_user.get("email") or current_user.get("sub")

    reserved_house = houses_collection.find_one({"reserved_by": email})
    if reserved_house:
        reserved_house["_id"] = str(reserved_house["_id"])
        return jsonify(reserved_house)
    return jsonify({"message": "House not found"}), 404


# Route: Unreserve a house (cancel reservation)
@house_bp.route("/selected-choices/unreserve-house", methods=["POST"])
@token_required
def unreserve_house(current_user):
    email = current_user.get("email") or current_user.get("sub")

    result = houses_collection.update_one(
        {"reserved_by": email},
        {"$unset": {"reserved_by": "", "status": ""}}
    )

    if result.modified_count > 0:
        return jsonify({"message": "House unreserved successfully."})
    return jsonify({"error": "No reserved house to unreserve."}), 400
