import os

SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/choices_extras_db")
FLASK_ENV = os.getenv("FLASK_ENV", "development")
