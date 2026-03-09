from middleware.role_required import role_required  
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity
from pymongo import MongoClient
from routes.auth_routes import auth_bp
from routes.house_routes import house_bp 
from routes.selected_choices_routes import selected_choices_bp  
from routes.order_routes import order_bp 
from flask import Flask, send_from_directory
import os
from werkzeug.security import generate_password_hash
from config import SECRET_KEY, MONGO_URI




app = Flask(
    __name__,
    static_url_path='/static',
    static_folder='static',
    template_folder='frontend/html'
)


CORS(app)

app.config["JWT_SECRET_KEY"] = SECRET_KEY
jwt = JWTManager(app)

# Connect to MongoDB
client = MongoClient(MONGO_URI)
db = client["home_choices_platform"]

# Collections to ensure they exist
collections = ["users", "houses", "orders", "selected_choices"]

def create_collections():
    existing_collections = db.list_collection_names()
    for collection in collections:
        if collection not in existing_collections:
            db.create_collection(collection)
            print(f"Collection '{collection}' created.")
        else:
            print(f"Collection '{collection}' already exists.")

# Initialize collections when app starts
create_collections()

# Register Blueprints (routes)
app.register_blueprint(auth_bp, url_prefix="/auth")
app.register_blueprint(house_bp, url_prefix="/house")
app.register_blueprint(selected_choices_bp, url_prefix="/selected-choices")
app.register_blueprint(order_bp, url_prefix="/orders")  



# Serve the frontend from Flask
@app.route("/")
def serve_index():
    return send_from_directory("frontend/html", "index.html")

@app.route("/<path:path>")
def serve_static_files(path):
    return send_from_directory("frontend/html", path) 

@app.route('/<path:filename>')
def serve_html(filename):
    return send_from_directory(os.path.join(app.static_folder, 'html'), filename)

@app.route('/assets/<path:filename>')
def serve_assets(filename):
    return send_from_directory("frontend/assets", filename)

@app.route('/static/house_images/<filename>')
def serve_image(filename):
    return send_from_directory('static/house_images', filename)

@app.route('/static/options/walls/<path:filename>')
def serve_wall_panels(filename):
    return send_from_directory(os.path.join(app.static_folder, 'options/walls'), filename)


# Protected Route (Only accessible with a valid token)
@app.route("/protected-route", methods=["GET"])
@jwt_required()
def protected():
    current_user = get_jwt_identity()
    return jsonify({"message": "This is a protected route!", "user": current_user})

# Admin-Only Route Admin-Only Route (Make sure this is included)
@app.route("/admin-only", methods=["GET"])
@jwt_required()
@role_required(["Admin"])  # Only Admins can access this route
def admin_dashboard():
    return jsonify({"message": "Welcome Admin! You have full access."})


# Developer-Only Route
@app.route("/developer-dashboard", methods=["GET"], endpoint="developer_dashboard_route") 
@jwt_required()
@role_required(["Developer"])  # Only Developers can access this route
def developer_dashboard_page_fixed():
    current_user = get_jwt_identity()  # Ensure identity is a string
    if not isinstance(current_user, str):
        return jsonify({"error": "Invalid token. User identity must be a string."}), 422
    
    return jsonify({"message": f"Welcome {current_user}! Manage home projects here."})

# Supplier-Only Route
@app.route("/supplier-dashboard", methods=["GET"], endpoint="supplier_dashboard_route")
@jwt_required()
@role_required(["Supplier"])  # Only Suppliers can access this route
def supplier_dashboard_page():
    return jsonify({"message": "Welcome Supplier! Manage your orders here."})

# Function to Print All Routes
def list_routes():
    output = []
    for rule in app.url_map.iter_rules():
        methods = ','.join(rule.methods)
        output.append(f"{rule.rule} → {methods}")

    print("\n Available API Routes:")
    print("\n".join(sorted(output)))  # Sort for better readability
    
    
    
if __name__ == "__main__":
    list_routes()
    app.run(host="127.0.0.1", port=5000, debug=True)


