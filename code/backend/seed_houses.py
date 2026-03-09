from datetime import datetime
from pymongo import MongoClient

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["home_choices_platform"]
houses_collection = db["houses"]

houses = [
    {
        "name": "Wigston Meadows - Plot 298",
        "location": "Wigston, Leicester",
        "postcode": "LE18 1NQ",
        "latitude": 52.5854,
        "longitude": -1.0975,
        "base_price": 295000,
        "layout": "3BHK",
        "description": "Spacious family home at Wigston Meadows with garden views.",
        "images": [
            "/static/house_images/house1.jpg",
            "/static/house_images/house1.1.jpg",
            "/static/house_images/house1.2.jpg",
        ],
        "layout_image": "/static/house_images/house1_layout.jpg",
        "bedrooms": "3",
        "bathrooms": "2",
        "area": "1050 sqft",
        "parking": "Yes",
        "garden_balcony": "Garden",
        "room_config": {
            "Bedroom": 3,
            "Bathroom": 2,
        },
        "status": "available",
        "created_at": datetime.utcnow()
    },
    {
        "name": "Wigston Meadows - Plot 307",
        "location": "Wigston, Leicester",
        "postcode": "LE18 1NQ",
        "latitude": 52.5841,
        "longitude": -1.0982,
        "base_price": 325000,
        "layout": "4BHK",
        "description": "Modern 4-bedroom home ideal for families and professionals.",
        "images": [
            "/static/house_images/house2.jpg",
            "/static/house_images/house2.1.jpg",
            "/static/house_images/house2.2.jpg",
        ],
        "layout_image": "/static/house_images/house2_layout.jpg",
        "bedrooms": "4",
        "bathrooms": "2",
        "area": "1550 sqft",
        "parking": "Yes",
        "garden_balcony": "Garden",
        "room_config": {
            "Bedroom": 4,
            "Bathroom": 2,
        },
        "status": "available",
        "created_at": datetime.utcnow()
    },
    {
        "name": "Hollygate Green - Plot 18",
        "location": "Leicestershire, Nottinghamshire border",
        "postcode": "NG12 3HE",
        "latitude": 52.9117,
        "longitude": -1.0779,
        "base_price": 310000,
        "layout": "3BHK",
        "description": "A contemporary 3-bedroom home with great community features.",
        "images": [
            "/static/house_images/house3.jpg",
            "/static/house_images/house3.1.jpg",
            "/static/house_images/house3.2.jpg",
        ],
        "layout_image": "/static/house_images/house3_layout.jpg",
        "bedrooms": "3",
        "bathrooms": "2",
        "area": "1220 sqft",
        "parking": "Yes",
        "garden_balcony": "Garden",
        "room_config": {
            "Bedroom": 3,
            "Bathroom": 2,
        },
        "status": "available",
        "created_at": datetime.utcnow()
    }
]

# Insert houses
result = houses_collection.insert_many(houses)
print(f"Inserted house IDs: {[str(_id) for _id in result.inserted_ids]}")
