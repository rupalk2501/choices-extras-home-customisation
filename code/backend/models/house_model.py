from pymongo import MongoClient  # Used to connect to MongoDB
from bson import ObjectId        # Used to work with MongoDB ObjectIds
import requests                  # Used to make HTTP requests (to get coordinates)
from datetime import datetime    # To timestamp when a house is added

# Connect to the MongoDB server running locally
client = MongoClient("mongodb://localhost:27017/")
# Use the database named 'home_choices_platform'
db = client["home_choices_platform"]
# Access the 'houses' collection inside the database
houses_collection = db["houses"]

# Function to get latitude and longitude from a postal code using OpenStreetMap API
def get_coords_from_pin(pin):
    url = f"https://nominatim.openstreetmap.org/search?postalcode={pin}&country=India&format=json"
    # Send the GET request with a custom User-Agent header
    res = requests.get(url, headers={"User-Agent": "house-app"})
    data = res.json()
    # If data is found, return the first result's lat/lon as floats
    if data:
        return float(data[0]["lat"]), float(data[0]["lon"])
    return None, None  # If no results, return None

# Function to add a new house to the database
def add_house(name, location, base_price, layout, description,
              image_urls, layout_image, postcode, latitude, longitude,
              bedrooms, bathrooms, area, parking, garden_balcony, room_config):
    
    # Create a dictionary containing all house details
    house = {
        "name": name,
        "location": location,
        "postcode": postcode,
        "latitude": latitude,
        "longitude": longitude,
        "base_price": base_price,
        "layout": layout,
        "description": description,
        "images": image_urls,
        "layout_image": layout_image,
        "bedrooms": bedrooms,
        "bathrooms": bathrooms,
        "area": area,
        "parking": parking,
        "garden_balcony": garden_balcony,
        "room_config": room_config,
        "status": "available",  # Default status
        "created_at": datetime.utcnow()  # Timestamp
    }

    # Insert the house into the database and store the generated _id
    result = houses_collection.insert_one(house)
    house["_id"] = str(result.inserted_id)  # Convert _id to string for easy use
    return house

# Function to get a summary list of all houses (with optional query filter)
def get_all_houses(query=None):
    if query is None:
        query = {}

    # Find houses with only selected fields for efficiency
    houses = list(houses_collection.find(query, {
        "_id": 1, "name": 1, "location": 1, "base_price": 1, 
        "layout": 1, "description": 1, "default_choices": 1, 
        "house_image": 1, "layout_image": 1
    }))
    
    # Convert ObjectId to string for all returned houses
    for house in houses:
        house["_id"] = str(house["_id"])
    return houses

# Function to search/filter houses using various criteria
def find_houses(filters):
    query = {}

    # If a house ID is provided, try converting it to ObjectId
    if "house_id" in filters:
        try:
            query["_id"] = ObjectId(filters["house_id"])
        except:
            return []  # If conversion fails, return empty result

    # Search by name using case-insensitive partial match
    if "name" in filters:
        query["name"] = {"$regex": filters["name"], "$options": "i"}

    # Search by location similarly
    if "location" in filters:
        query["location"] = {"$regex": filters["location"], "$options": "i"}

    # Filter by price range if given
    if "min_price" in filters or "max_price" in filters:
        query["base_price"] = {}
        if "min_price" in filters:
            query["base_price"]["$gte"] = filters["min_price"]
        if "max_price" in filters:
            query["base_price"]["$lte"] = filters["max_price"]

    # Filter by number of bedrooms
    if "min_bedrooms" in filters or "max_bedrooms" in filters:
        query["bedrooms"] = {}
        if "min_bedrooms" in filters:
            query["bedrooms"]["$gte"] = filters["min_bedrooms"]
        if "max_bedrooms" in filters:
            query["bedrooms"]["$lte"] = filters["max_bedrooms"]

    # Perform the query and convert ObjectIds to strings
    houses = list(houses_collection.find(query))
    for house in houses:
        house["_id"] = str(house["_id"])
    return houses
