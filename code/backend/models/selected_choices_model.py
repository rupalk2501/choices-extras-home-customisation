from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["home_choices_platform"]  

# Get references to the necessary collections
selected_choices_collection = db["selected_choices"]  
houses_collection = db["houses"]  


# Utility to convert ObjectId fields to strings
def convert_document_ids(document):
    if document:
        document["_id"] = str(document["_id"])
        if "house_id" in document and isinstance(document["house_id"], ObjectId):
            document["house_id"] = str(document["house_id"])
    return document


# Calculate total price based on base price + extras
def calculate_total_price(house_id, selected_extras):
    try:
        house_id_obj = ObjectId(house_id) if ObjectId.is_valid(house_id) else house_id
        house = houses_collection.find_one({"_id": house_id_obj})

        if not house:
            return None  # If house doesn't exist

        base_price = house.get("base_price", 0)

        # Sum prices of selected extra items
        extra_cost = sum(
            item.get("price", 0) for item in selected_extras.values() if isinstance(item, dict)
        )

        total_price = base_price + extra_cost
        return total_price
    except Exception as e:
        print(f"Error in calculate_total_price: {e}")
        return None


# Save or update buyer’s customization for a house
def save_buyer_choices(email, house_id, selected_standard, selected_extras):
    try:
        selected_extras = selected_extras if isinstance(selected_extras, dict) else {}
        total_price = calculate_total_price(house_id, selected_extras)

        if total_price is None:
            return {"error": "House not found or total price calculation failed"}

        house_id_obj = ObjectId(house_id) if ObjectId.is_valid(house_id) else house_id

        # Check if this buyer already made a selection for this house
        existing_selection = selected_choices_collection.find_one({"email": email, "house_id": house_id_obj})

        # Format selected standard features
        structured_standard = []
        for item in selected_standard:
            if isinstance(item, dict):
                structured_standard.append({
                    "name": item.get("name"),
                    "category": item.get("category", "Unknown")
                })
            else:
                structured_standard.append({
                    "name": item,
                    "category": "Unknown"
                })

        # Format selected extras
        structured_extras = {}
        for name, data in selected_extras.items():
            structured_extras[name] = {
                "price": data.get("price", 0) if isinstance(data, dict) else data,
                "category": data.get("category", "Unknown") if isinstance(data, dict) else "Unknown"
            }

        # Build the full customization object
        buyer_selection = {
            "email": email,
            "house_id": house_id_obj,
            "selected_standard": structured_standard,
            "selected_extras": structured_extras,
            "total_extra_cost": sum(val.get("price", 0) for val in structured_extras.values()),
            "total_price": total_price,
            "updated_at": datetime.utcnow()
        }

        # Update if selection exists, else insert new one
        if existing_selection:
            try:
                selected_choices_collection.update_one(
                    {"_id": existing_selection["_id"]},
                    {"$set": buyer_selection}
                )
                buyer_selection["_id"] = str(existing_selection["_id"])
                buyer_selection["house_id"] = str(house_id_obj)
                return {
                    "message": "Customization updated successfully!",
                    "selection": buyer_selection
                }
            except Exception as e:
                print(f"Error updating customization: {e}")
                return {"error": "Failed to update customization"}

        # New customization
        buyer_selection["created_at"] = datetime.utcnow()
        result = selected_choices_collection.insert_one(buyer_selection)
        buyer_selection["_id"] = str(result.inserted_id)
        buyer_selection["house_id"] = str(house_id_obj)

        return {"message": "Customization saved successfully!", "selection": buyer_selection}

    except Exception as e:
        print(f"Database Insert/Update Error: {e}")
        return {"error": "Database operation failed"}


# Get all customization choices made by a specific buyer
def get_buyer_choices(email):
    try:
        selections = list(selected_choices_collection.find({"email": email}))
        return [convert_document_ids(selection) for selection in selections]
    except Exception as e:
        print(f"Error fetching buyer choices: {e}")
        return {"error": "Failed to retrieve buyer selections"}


# Reserve a house for a buyer
def reserve_house(email, house_id):
    try:
        house_id_obj = ObjectId(house_id) if ObjectId.is_valid(house_id) else house_id

        # Un-reserve any house the buyer has already reserved
        previously_reserved = houses_collection.find_one({"reserved_by": email})
        if previously_reserved:
            houses_collection.update_one(
                {"_id": previously_reserved["_id"]},
                {"$unset": {"reserved_by": ""}}
            )
            selected_choices_collection.delete_one({
                "email": email,
                "house_id": previously_reserved["_id"]
            })

        # Check if the target house exists
        house = houses_collection.find_one({"_id": house_id_obj})
        if not house:
            return {"error": "House not found"}, 404

        # If already reserved by someone else
        if "reserved_by" in house and house["reserved_by"]:
            if house["reserved_by"] == email:
                return {"message": "You have already reserved this house!", "house": house}, 200
            else:
                return {"error": "House is already reserved by another buyer."}, 403

        # Reserve the house for this buyer
        houses_collection.update_one(
            {"_id": house_id_obj},
            {"$set": {"reserved_by": email}}
        )

        # Update or insert reservation status into selected_choices
        selected_choices_collection.update_one(
            {"email": email},
            {"$set": {
                "house_id": house_id_obj,
                "status": "reserved"
            }},
            upsert=True
        )

        # Return updated house info
        updated_house = houses_collection.find_one({"_id": house_id_obj})
        if updated_house:
            updated_house["_id"] = str(updated_house["_id"])
            return {
                "message": "House successfully reserved!",
                "house": updated_house
            }, 201

        return {"error": "Failed to update reservation"}, 500

    except Exception as e:
        print(f"Error in reserve_house: {e}")
        return {"error": "Internal server error"}, 500
