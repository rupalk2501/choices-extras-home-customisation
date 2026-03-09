from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime
from flask import jsonify

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["home_choices_platform"]

# Access collections from the database
houses_collection = db["houses"]
orders_collection = db["orders"]
suppliers_collection = db["suppliers"]
selected_choices_collection = db["selected_choices"]
users_collection = db["users"]
notifications_collection = db["notifications"]


# Function to Place an Order
def place_order(email, selection_id, selected_extras={}):
    print("place_order() called with:", email, selection_id, selected_extras)
    try:
        # Convert selection_id to ObjectId
        selection_id_obj = ObjectId(selection_id) if ObjectId.is_valid(selection_id) else None
        if not selection_id_obj:
            return jsonify({"error": "Invalid Selection ID"}), 400

        # Prevent placing multiple orders for the same selection
        existing_order = orders_collection.find_one({
            "email": email,
            "selection_id": selection_id_obj
        })
        if existing_order:
            return jsonify({"error": "You have already placed an order for this customization."}), 400

        # Fetch the selected customization
        selected_choice = selected_choices_collection.find_one({"_id": selection_id_obj})
        if not selected_choice:
            return jsonify({"error": "Selection not found"}), 404

        # Validate the associated house
        house_id_raw = selected_choice.get("house_id")
        house_id = ObjectId(house_id_raw) if ObjectId.is_valid(str(house_id_raw)) else None
        if not house_id:
            return jsonify({"error": "House ID not found in selection"}), 400

        house = houses_collection.find_one({"_id": house_id})
        if not house:
            return jsonify({"error": "House not found!"}), 404

        # Check if the house is already reserved
        if house.get("status") == "reserved" and house.get("reserved_by") != email:
            return jsonify({"error": "House is already reserved!"}), 400

        base_price = house.get("base_price", 0)
        raw_selected_standard = selected_choice.get("selected_standard", [])

        # Format the selected standard features
        selected_standard = {
            item["name"]: {
                "name": item["name"],
                "delivery_date": None,
                "category": item.get("category", "Unknown")
            }
            for item in raw_selected_standard if isinstance(item, dict)
        }

        # Handle selected extras from the frontend
        selected_extras = selected_extras or {}

        # Calculate cost of standard features if formatted as string
        standard_cost = 0
        for label in raw_selected_standard:
            if isinstance(label, str) and "(+ $" in label:
                try:
                    price_part = label.split("(+ $")[-1].replace(")", "").replace(",", "")
                    standard_cost += int(price_part)
                except:
                    print(f"Could not parse price from: {label}")

        # Format extras into proper structure
        formatted_extras = {}
        for item, obj in selected_extras.items():
            formatted_extras[item] = {
                "name": item,
                "price": obj.get("price", 0),
                "status": "Pending",
                "delivery_date": None,
                "category": obj.get("category", "Unknown")
            }

        extras_cost = sum(obj.get("price", 0) for obj in selected_extras.values())
        total_cost = base_price + standard_cost + extras_cost

        # Final order structure
        order = {
            "email": email,
            "selection_id": selection_id_obj,
            "house_id": house_id,
            "selected_standard": selected_standard,
            "selected_extras": formatted_extras,
            "base_price": base_price,
            "standard_cost": standard_cost,
            "extras_cost": extras_cost,
            "total_cost": total_cost,
            "status": "Pending",
            "supplier_status": {},
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }

        result = orders_collection.insert_one(order)
        print("Inserted Order ID:", result.inserted_id)

        # Mark the house as reserved
        houses_collection.update_one(
            {"_id": house_id},
            {"$set": {"status": "reserved"}}
        )

        # Convert ObjectIds and dates for response
        order["_id"] = str(result.inserted_id)
        order["selection_id"] = str(order["selection_id"])
        order["house_id"] = str(order["house_id"])
        order["created_at"] = order["created_at"].isoformat()
        order["updated_at"] = order["updated_at"].isoformat()

        return jsonify({"message": "Order placed successfully!", "order": order}), 201

    except Exception as e:
        print("Error placing order:", e)
        return jsonify({"error": "Database operation failed"}), 500



# Function for Developers to Track Orders
def track_orders():
    try:
        orders = list(orders_collection.find({}))
        if not orders:
            return {"message": "No orders found"}

        enriched_orders = []

        for order in orders:
            order_id = str(order["_id"])
            house_id = order.get("house_id")
            if isinstance(house_id, ObjectId):
                house_id = str(house_id)

            # Get house name
            house = houses_collection.find_one({"_id": ObjectId(house_id)}) if ObjectId.is_valid(house_id) else None
            house_name = house["name"] if house else "N/A"

            # Get buyer name
            buyer = users_collection.find_one({"email": order.get("email")})
            buyer_name = buyer.get("name") if buyer else "N/A"

            # Supplier status formatting
            supplier_status = order.get("supplier_status", {})
            formatted_status = []
            for supplier, status in supplier_status.items():
                if isinstance(status, dict) and status.get("status"):
                    formatted_status.append(f"{supplier}: {status['status']}")
                else:
                    formatted_status.append(f"{supplier}: {status}")

            enriched_orders.append({
                "order_id": order_id,
                "house": house_name,
                "buyer_name": buyer_name,
                "extras": order.get("selected_extras", {}),
                "total_cost": order.get("total_cost", 0),
                "status": "<br>".join(formatted_status) if formatted_status else "Pending",
                "created_at": order["created_at"].isoformat(),
                "updated_at": order["updated_at"].isoformat(),
                "invoice_available": True
            })

        return {"orders": enriched_orders}

    except Exception as e:
        print(f"Order Tracking Error: {e}")
        return {"error": "Failed to fetch orders"}



# Function to Update Supplier Status for a Specific Item
def update_supplier_status(order_id, supplier_name, item_name, item_type, status):
    try:
        # Find the order by ID
        order = orders_collection.find_one({"_id": ObjectId(order_id)})
        if not order:
            return {"error": "Order not found!"}

        # Build dynamic field paths
        field_path = f"selected_{item_type}s.{item_name}.status"
        supplier_field = f"selected_{item_type}s.{item_name}.supplier"
        supplier_status_path = f"supplier_status.{item_name}"

        # Update the order document
        result = orders_collection.update_one(
            {"_id": ObjectId(order_id)},
            {
                "$set": {
                    field_path: status,
                    supplier_field: supplier_name,
                    supplier_status_path: status,
                    "updated_at": datetime.utcnow()
                }
            }
        )

        if result.modified_count == 0:
            return {"error": "No updates made"}


        # Prepare updated order for response
        updated_order = orders_collection.find_one({"_id": ObjectId(order_id)})
        updated_order["_id"] = str(updated_order["_id"])
        updated_order["selection_id"] = str(updated_order.get("selection_id", ""))
        updated_order["house_id"] = str(updated_order.get("house_id", ""))

        updated_order["selected_standard"] = updated_order.get("selected_standard", {})
        updated_order["selected_extras"] = updated_order.get("selected_extras", {})

        return {
            "message": "Supplier status updated!",
            "order": updated_order
        }

    except Exception as e:
        print(f"Supplier Status Update Error: {e}")
        return {"error": "Failed to update supplier status"}
