from flask import Blueprint, request, jsonify, render_template, make_response, current_app
from bson import ObjectId
from models.order_model import (
    place_order,
    track_orders,
    update_supplier_status,
    orders_collection,
    houses_collection,
    users_collection,
    selected_choices_collection
)
from middleware.auth_middleware import token_required
from xhtml2pdf import pisa
from io import BytesIO
import os
from datetime import datetime
from bson.errors import InvalidId 

# Create Blueprint for order-related routes
order_bp = Blueprint("order_bp", __name__)


# Route: Buyer places a new order
@order_bp.route("/place", methods=["POST"])
@token_required
def place_new_order(current_user):
    data = request.get_json()
    email = current_user.get("email") or current_user.get("sub")
    house_id = data.get("house_id")

    # Prepare selected standard choices
    raw_standard = data.get("selected_standard", [])
    selected_standard = [
        {
            "name": item.get("name"),
            "category": item.get("category"),
            "delivery_date": None
        }
        for item in raw_standard if isinstance(item, dict)
    ]

    selected_extras = data.get("selected_extras", {})

    if not house_id:
        return jsonify({"error": "House ID is required to save customization!"}), 400

    # Save customization before placing the order
    from models.selected_choices_model import save_buyer_choices
    customization_response = save_buyer_choices(email, house_id, selected_standard, selected_extras)

    if "error" in customization_response:
        return jsonify({"error": customization_response["error"]}), 400

    selection_id = customization_response.get("selection", {}).get("_id")
    if not selection_id:
        return jsonify({"error": "Failed to fetch selection ID"}), 500

    # Place the order
    order_response = place_order(email, selection_id, selected_extras)
    return order_response


# Route: Developer views all orders
@order_bp.route("/track", methods=["GET"])
@token_required
def track_orders_by_developer(current_user):
    if current_user.get("role", "").lower() != "developer":
        return jsonify({"error": "Unauthorized!"}), 403

    response = track_orders()
    return jsonify(response), 200


# Route: Buyer views their own orders
@order_bp.route("/my-orders", methods=["GET"])
@token_required
def get_my_orders(current_user):
    email = current_user.get("email") or current_user.get("sub")
    orders = list(orders_collection.find({"email": email}))
    result = []

    for order in orders:
        house_obj = houses_collection.find_one({"_id": ObjectId(order.get("house_id"))})
        house_name = house_obj["name"] if house_obj else "Unknown"

        result.append({
            "order_id": str(order["_id"]),
            "house": house_name,
            "house_id": str(house_obj["_id"]) if house_obj else None,
            "extras": order.get("selected_extras", {}),
            "total_cost": order.get("total_cost", 0),
            "status": order.get("status", "Pending"),
            "created_at": order["created_at"].isoformat(),
            "updated_at": order["updated_at"].isoformat(),
            "invoice_available": True
        })

    return jsonify({"orders": result}), 200


# Route: Supplier views all orders
@order_bp.route("/supplier-orders", methods=["GET"])
@token_required
def get_supplier_orders(current_user):
    if current_user.get("role", "").lower() != "supplier":
        return jsonify({"error": "Unauthorized!"}), 403

    orders = list(orders_collection.find({}))
    result = []

    for order in orders:
        house = houses_collection.find_one({"_id": order.get("house_id")})
        result.append({
            "order_id": str(order["_id"]),
            "house": {
                "id": str(house["_id"]) if house else None,
                "name": house["name"] if house else "Unknown"
            },
            "extras": order.get("selected_extras", {}),
            "total_cost": order.get("total_cost", 0),
            "status": order.get("status", "Pending"),
            "created_at": order["created_at"].isoformat(),
            "updated_at": order["updated_at"].isoformat(),
            "invoice_available": True
        })

    return jsonify({"orders": result}), 200


# Route: Generate invoice PDF for an order
@order_bp.route('/invoice/<order_id>')
def generate_invoice(order_id):
    try:
        order = orders_collection.find_one({"_id": ObjectId(order_id)})
        if not order:
            return "Order not found", 404

        house = houses_collection.find_one({"_id": order["house_id"]})
        user = users_collection.find_one({"email": order["email"]})
        selection = selected_choices_collection.find_one({"_id": order["selection_id"]})

        logo_path = os.path.join(current_app.root_path, 'static', 'images', 'logo.png')

        selected_extras = selection.get("selected_extras", {}) if selection else {}
        selected_standard = selection.get("selected_standard", []) if selection else []

       
        for key, val in selected_extras.items():
            if 'hex' in val:
                val['color_hex'] = val['hex']

        rendered_html = render_template(
            "invoice_template.html",
            order=order,
            house=house,
            user=user,
            selection=selection,
            logo_path=logo_path,
            all_extras=selected_extras,
            selected_standard=selected_standard
        )

        pdf = BytesIO()
        pisa_status = pisa.CreatePDF(rendered_html, dest=pdf)

        if pisa_status.err:
            return "PDF generation failed", 500

        response = make_response(pdf.getvalue())
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = f'attachment; filename=invoice_{order_id}.pdf'
        return response

    except Exception as e:
        print("Invoice generation error:", e)
        return "Internal Server Error", 500



# Route: Get order details by ID
@order_bp.route("/<order_id>", methods=["GET"])
@token_required
def get_order_by_id(current_user, order_id):
    try:
        email = current_user.get("email") or current_user.get("sub")
        role = current_user.get("role", "").lower()

        try:
            order_obj_id = ObjectId(order_id)
        except InvalidId:
            return jsonify({"error": "Invalid order ID"}), 400

        order = orders_collection.find_one({"_id": order_obj_id})
        if not order:
            return jsonify({"error": "Order not found"}), 404

        if role == "home buyer" and order["email"] != email:
            return jsonify({"error": "Unauthorized access"}), 403

        house = houses_collection.find_one({"_id": order["house_id"]}) if order.get("house_id") else None
        user = users_collection.find_one({"email": order["email"]})

        selected_extras = order.get("selected_extras", {})

        for key, val in selected_extras.items():
            if 'hex' in val:
                val['color_hex'] = val['hex']

        selected_standard = order.get("selected_standard", {})
        supplier_status = order.get("supplier_status", {})

        for key, status in supplier_status.items():
            if key in selected_standard:
                selected_standard[key]["status"] = status
            if key in selected_extras:
                selected_extras[key]["status"] = status

        response = {
            "order_id": str(order["_id"]),
            "email": order["email"],
            "house": {
                "name": house["name"],
                "location": house["location"],
                "id": str(house["_id"])
            } if house else None,
            "user": user.get("name") if user else "N/A",
            "base_price": order.get("base_price", 0),
            "standard_cost": order.get("standard_cost", 0),
            "extras_cost": order.get("extras_cost", 0),
            "total_cost": order.get("total_cost", 0),
            "status": order.get("status", "Pending"),
            "buyer_status": order.get("buyer_status", "Pending"),
            "created_at": order["created_at"].isoformat(),
            "updated_at": order["updated_at"].isoformat(),
            "selected_standard": selected_standard,
            "selected_extras": selected_extras,
            "supplier_status": supplier_status
        }

        return jsonify({"order": response}), 200

    except Exception as e:
        print("Error fetching order details:", e)
        return jsonify({"error": "Failed to fetch order details"}), 500


# Route: Developer updates delivery dates for an order
@order_bp.route("/update-delivery-dates", methods=["PUT"])
@token_required
def update_delivery_dates(current_user):
    if current_user.get("role", "").lower() != "developer":
        return jsonify({"error": "Unauthorized"}), 403

    data = request.get_json()
    order_id = data.get("order_id")
    updates = data.get("updates", {})

    if not order_id:
        return jsonify({"error": "Missing order_id"}), 400

    try:
        update_fields = {}

        if data.get("buyer_status"):
            update_fields["buyer_status"] = data["buyer_status"]

        if "standards" in updates:
            for key, val in updates["standards"].items():
                delivery_date = val.get("delivery_date")
                update_fields[f"standard_delivery.{key}"] = delivery_date
                update_fields[f"selected_standard.{key}.delivery_date"] = delivery_date

        if "extras" in updates:
            for key, val in updates["extras"].items():
                update_fields[f"selected_extras.{key}.delivery_date"] = val.get("delivery_date")

        result = orders_collection.update_one(
            {"_id": ObjectId(order_id)},
            {"$set": update_fields}
        )

        if result.modified_count == 0:
            return jsonify({"error": "No updates were made"}), 400

        return jsonify({"message": "Delivery dates updated"}), 200

    except Exception as e:
        print("Error in update_delivery_dates:", e)
        return jsonify({"error": "Server error"}), 500


# Route: Supplier updates item status in order
@order_bp.route("/update-status", methods=["PUT"])
@token_required
def supplier_update_order_status(current_user):
    if current_user.get("role", "").lower() != "supplier":
        return jsonify({"error": "Unauthorized"}), 403

    data = request.get_json()
    required_fields = ["order_id", "supplier_name", "item_name", "item_type", "status"]
    if not all(field in data for field in required_fields):
        return jsonify({"error": "Missing required fields!"}), 400

    response = update_supplier_status(
        order_id=data["order_id"],
        supplier_name=data["supplier_name"],
        item_name=data["item_name"],
        item_type=data["item_type"],
        status=data["status"]
    )

    return jsonify(response), 200 if "order" in response else 400
