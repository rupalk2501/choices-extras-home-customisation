from pymongo import MongoClient            # To interact with MongoDB
from flask_bcrypt import Bcrypt            # For hashing passwords securely

# Connect to MongoDB running locally
client = MongoClient("mongodb://localhost:27017/")
db = client["home_choices_platform"]       # Select the database
users_collection = db["users"]             # Select the users collection

# Initialize Bcrypt for password hashing
bcrypt = Bcrypt()

# Allowed roles a user can have in the system
ALLOWED_ROLES = ["Home Buyer", "Developer", "Supplier"]


# Function to create a new user with hashed password
def create_user(name, email, password, role):
    # Validate the role
    if role not in ALLOWED_ROLES:
        print(f" Invalid Role Attempt: {role}")
        return None  # Reject invalid roles

    try:
        # Securely hash the password before storing
        hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')

        # Construct user object
        user = {
            "name": name,
            "email": email.lower(),  # Store email in lowercase
            "password": hashed_pw,
            "role": role
        }

        # Insert into the users collection
        users_collection.insert_one(user)
        print(f" User inserted into MongoDB: {user}")
        return user

    except Exception as e:
        print(f" Database Insert Error: {e}")
        return None

# Function to find and return a user by their email
def find_user_by_email(email):
    return users_collection.find_one({"email": email})
