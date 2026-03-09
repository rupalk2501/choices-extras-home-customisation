import os
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from pymongo import MongoClient
from datetime import datetime
from bson import ObjectId

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["home_choices_platform"]
orders_collection = db["orders"]
invoices_collection = db["invoices"]

# Function to Generate Invoice
def generate_invoice(order_id):
    try:
        # Fetch order from MongoDB
        order = orders_collection.find_one({"_id": order_id})

        if not order:
            print("❌ Order not found in MongoDB!")
            return

        # Debug: Print the retrieved order
        print("Retrieved Order from MongoDB:", order)

        # Extract Data (Using `.get()` to prevent KeyErrors)
        email = order.get("email", "Not Available")
        house_id = order.get("house_id", "Not Available")
        status = order.get("status", "Not Available")
        selected_extras = order.get("selected_extras", {})

        # If `selected_standard` is missing, return a default value
        selected_standard = order.get("selected_standard", ["Not Available"])

        # Fetch total_price from "total_cost" in the order
        total_extra_cost = order.get("total_extra_cost", 0)
        total_price = order.get("total_cost", 0)  # ✅ FIXED: Correct field name

        # Debug: Print total price before storing in MongoDB
        print(f"Total Price Retrieved: {total_price}")

        # Invoice file path
        invoice_folder = "invoices"
        os.makedirs(invoice_folder, exist_ok=True)  # Ensure folder exists
        invoice_filename = f"{invoice_folder}/invoice_{order_id}.pdf"

        # Create PDF
        c = canvas.Canvas(invoice_filename, pagesize=A4)
        c.setFont("Helvetica", 12)

        # Add Invoice Header
        c.drawString(200, 800, "🏠 Home Choices Invoice")
        c.drawString(50, 780, f"Invoice ID: {order_id}")
        c.drawString(50, 760, f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        c.drawString(50, 740, f"Buyer Email: {email}")

        c.drawString(50, 700, "🔹 House Details:")
        c.drawString(70, 680, f"House ID: {house_id}")
        c.drawString(70, 660, f"Status: {status}")

        # Selected Standard Features
        c.drawString(50, 620, "🛠 Selected Standard Features:")
        y = 600
        for item in selected_standard:
            c.drawString(70, y, f"- {item}")
            y -= 20

        # Selected Extra Features
        c.drawString(50, y - 20, "✨ Selected Extra Features:")
        y -= 40
        for item, price in selected_extras.items():
            c.drawString(70, y, f"- {item}: £{price}")
            y -= 20

        c.drawString(50, y - 20, f"Total Extra Cost: £{total_extra_cost}")
        c.drawString(50, y - 40, f"Grand Total: £{total_price}")

        c.save()  # Save PDF

        # Store Invoice in MongoDB (Ensuring Correct Total Price)
        invoice_data = {
            "order_id": order_id,
            "email": email,
            "invoice_file": invoice_filename,
            "date": datetime.now(),
            "total_price": total_price  # ✅ FIXED: Now correctly stored
        }
        invoices_collection.insert_one(invoice_data)

        print(f"Invoice generated: {invoice_filename}")

    except Exception as e:
        print(f"Invoice Generation Error: {e}")

        # Debugging step: Fetch order again and print
        print(f"DEBUG: Looking for Order ID: {order_id}")
        order = orders_collection.find_one({"_id": order_id})
        print(f"DEBUG: Fetched Order from DB: {order}")
