# Choices & Extras Management System for New Home Developers

## Author

**Rupal Kadam**
MSc Cloud Computing - University of Leicester

---

# Project Overview

The **Choices & Extras Management System** is a full-stack web application that enables home buyers to customise newly built houses by selecting standard features and optional upgrades.

Buyers can browse available houses, reserve a property, and personalise it by choosing upgrades such as flooring, kitchen appliances, lighting, bathroom fittings, and smart home features.

The system automatically calculates the total cost based on selected extras. Developers and suppliers can manage orders, track delivery status, and update construction progress.

This platform improves transparency and simplifies the home-customisation process for new home developments.

---

# Key Features

### User Authentication & Role Management

* Secure login and signup using JWT authentication
* Role-based access control for:

  * Home Buyers
  * Developers
  * Suppliers
  * Admin

### House Selection

* Buyers can browse available houses
* Houses include layout details, images, and base price
* Buyers must reserve a house before customising it

### Customisation System

Buyers can select:

**Standard Features**

* Included in the base house price

**Optional Extras**

* Premium upgrades with additional cost

Customisation categories include:

* Kitchen
* Bathroom
* Flooring
* Lighting
* Storage
* Heating
* Furnishings
* Wall finishes

### Dynamic Pricing

* The total price updates automatically when extras are selected
* Standard choices remain free

### Order Management

* Buyers place orders for customisations
* Developers monitor orders and project progress
* Suppliers update delivery status

### Invoice Generation

* PDF invoices are generated dynamically
* Buyers can download invoices for their orders

### Notifications

* Buyers receive order progress updates
* Developers receive supplier confirmations

---

# Technology Stack

## Backend

* Python
* Flask
* Flask-JWT-Extended (Authentication)
* Flask-CORS
* PyMongo

## Frontend

* HTML
* CSS
* JavaScript

## Database

* MongoDB

## Other Tools

* PDF generation for invoices
* Local MongoDB database for development

---

# Project Structure

```
choices-extras-home-customisation
│
├── docs
│
├── code
│   ├── backend
│   │   ├── routes
│   │   ├── models
│   │   ├── middleware
│   │   ├── utils
│   │   ├── static
│   │   ├── frontend
│   │   ├── app.py
│   │   └── config.py
│   │
│   └── requirements.txt
│
├── README.md
└── .gitignore
```

---

# Installation

## 1. Clone the repository

```
git clone https://github.com/YOUR_USERNAME/choices-extras-home-customisation.git
```

## 2. Navigate to the project directory

```
cd choices-extras-home-customisation/code
```

## 3. Install dependencies

```
pip install -r requirements.txt
```

## 4. Configure environment variables

Update `config.py` or create a `.env` file with:

```
MONGO_URI=mongodb://localhost:27017
SECRET_KEY=your_secret_key
```

---

# Running the Application

Start the backend server:

```
cd backend
python app.py
```

The application will run at:

```
http://127.0.0.1:5000
```

---

# Database

MongoDB is used to store application data.

Collections used in the system:

* users
* houses
* orders
* selected_choices
* notifications
* invoices

Some collections are automatically created when the application starts.

---

# Example API Routes

### Authentication

```
POST /auth/signup
POST /auth/login
GET /auth/user
```

### Houses

```
GET /house/view
POST /house/filter
POST /house/api/houses/reserve
```

### Customisation

```
POST /selected-choices/save-customization
GET /selected-choices/my-selections
```

### Orders

```
POST /orders/place
GET /orders/my-orders
GET /orders/invoice/<order_id>
```

---

# Future Improvements

Potential improvements for future development:

* Payment gateway integration
* AI-based recommendations for extras
* Analytics dashboard for developers
* Google Maps integration for property locations
* Supplier communication module
* Progressive Web App (PWA) support for mobile devices

## Project Documentation

The full MSc project report is available in the repository:

- Final Report (PDF): docs/rsk30_final_report.pdf
- Final Report (DOCX): docs/rsk30_final_report.docx

---

# License

This project was developed as part of an MSc dissertation project at the University of Leicester.
