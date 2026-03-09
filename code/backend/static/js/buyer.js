document.addEventListener("DOMContentLoaded", async () => {
    console.log("Buyer Dashboard Loaded");

    const reserveButton = document.getElementById("reserve-house-btn");
    const customizeButton = document.getElementById("customize-house-btn");
    const logoutButton = document.getElementById("logout-btn");
    const houseListDiv = document.getElementById("house-list");

    if (!reserveButton || !customizeButton || !logoutButton) {
        console.error("Error: Buttons not found in DOM.");
        return;
    }

    // Check if house is already reserved and enable customize button
    if (localStorage.getItem("house_reserved") === "true") {
        customizeButton.disabled = false;
    }

    // Function to fetch and display available houses
    async function fetchAvailableHouses() {
        const token = localStorage.getItem("token");
        if (!token) {
            alert("Unauthorized! Please log in.");
            window.location.href = "login.html";
            return;
        }

        try {
            const response = await fetch("http://127.0.0.1:5000/house/list", {
                method: "GET",
                headers: { "Authorization": `Bearer ${token}` }
            });

            const data = await response.json();

            if (response.ok) {
                houseListDiv.innerHTML = "<h3>Select a House to Reserve:</h3>";

                data.houses.forEach(house => {
                    const houseItem = document.createElement("div");
                    houseItem.className = "house";
                    houseItem.innerHTML = `
                        <h3>${house.name}</h3>
                        <p><strong>Location:</strong> ${house.location}</p>
                        <p><strong>Base Price:</strong> $${house.base_price}</p>
                        <p><strong>Layout:</strong> ${house.layout}</p>
                        <img src="http://127.0.0.1:5000${house.house_image}" alt="House Image" width="200">
                        <br>
                        <button class="select-btn" data-id="${house._id}">Reserve This House</button>
                    `;
                    houseListDiv.appendChild(houseItem);
                });

                // Add event listeners to reserve buttons
                document.querySelectorAll(".select-btn").forEach(button => {
                    button.addEventListener("click", async (event) => {
                        const houseId = event.target.getAttribute("data-id");
                        await reserveHouse(houseId);
                    });
                });

            } else {
                alert("Failed to load houses. Try again.");
            }

        } catch (error) {
            console.error("Error loading houses:", error);
            alert("Network error! Check backend connection.");
        }
    }

    // Reserve House Functionality
    async function reserveHouse(houseId) {
        const token = localStorage.getItem("token");
        if (!token) {
            alert("Unauthorized! Please log in.");
            window.location.href = "login.html";
            return;
        }

        try {
            const response = await fetch("http://127.0.0.1:5000/selected-choices/select-house", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${token}`
                },
                body: JSON.stringify({ house_id: houseId })
            });

            const data = await response.json();

            if (response.ok) {
                alert(data.message);
                localStorage.setItem("house_reserved", "true");
                localStorage.setItem("reserved_house_id", houseId);
                customizeButton.disabled = false; // Enable customization button
                window.location.href = `customize-house.html?house_id=${houseId}`;
            } else {
                alert(data.error || "Failed to reserve house.");
            }
        } catch (error) {
            console.error("Error reserving house:", error);
            alert("Error reserving house. Check backend connection.");
        }
    }

    // Handle Customize House Button
    customizeButton.addEventListener("click", () => {
        const reservedHouseId = localStorage.getItem("reserved_house_id");
        if (!reservedHouseId) {
            alert("No reserved house found. Please reserve a house first.");
            return;
        }
        window.location.href = `customize-house.html?house_id=${reservedHouseId}`;
    });

    // Logout Functionality
    logoutButton.addEventListener("click", () => {
        localStorage.removeItem("token");
        localStorage.removeItem("role");
        localStorage.removeItem("house_reserved");
        localStorage.removeItem("reserved_house_id");
        alert("Logged out successfully!");
        window.location.href = "login.html";
    });

    // Show available houses when reserve button is clicked
    reserveButton.addEventListener("click", () => {
        fetchAvailableHouses();
    });
});


document.addEventListener("DOMContentLoaded", function () {
    fetchOrders();
});

function fetchOrders() {
    const token = localStorage.getItem("token");

    fetch("http://127.0.0.1:5000/orders/my-orders", {
        method: "GET",
        headers: {
            "Authorization": `Bearer ${token}`
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.orders) {
            displayOrders(data.orders);
        } else {
            document.getElementById("orders-container").innerHTML = "<p>No orders found.</p>";
        }
    })
    .catch(error => console.error("Error fetching orders:", error));
}

function displayOrders(orders) {
    const ordersContainer = document.getElementById("orders-container");
    ordersContainer.innerHTML = ""; 

    orders.forEach(order => {
        const orderCard = document.createElement("div");
        orderCard.classList.add("order-card");

        orderCard.innerHTML = `
            <h3>Order ID: ${order._id}</h3>
            <p>Status: <strong>${order.status}</strong></p>
            <p>Selected Extras: ${Object.keys(order.selected_extras).join(", ") || "None"}</p>
            <p>Total Cost: £${order.total_cost}</p>
            <button class="invoice-btn" onclick="fetchInvoice('${order._id}')">Download Invoice</button>
        `;

        ordersContainer.appendChild(orderCard);
    });
}

function fetchInvoice(orderId) {
    const token = localStorage.getItem("token");

    fetch(`http://127.0.0.1:5000/orders/invoice/${orderId}`, {
        method: "GET",
        headers: {
            "Authorization": `Bearer ${token}`
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.invoice_file) {
            window.open(`http://127.0.0.1:5000/${data.invoice_file}`, "_blank");
        } else {
            alert("Invoice not found.");
        }
    })
    .catch(error => console.error("Error fetching invoice:", error));
}

const unreserveButton = document.getElementById("unreserve-house-btn");

unreserveButton.addEventListener("click", async () => {
    const token = localStorage.getItem("token");
    const reservedHouseId = localStorage.getItem("reserved_house_id");

    if (!reservedHouseId) {
        alert("No reserved house found.");
        return;
    }

    try {
        const res = await fetch("http://127.0.0.1:5000/selected-choices/unreserve-house", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Authorization": `Bearer ${token}`
            },
            body: JSON.stringify({ house_id: reservedHouseId })
        });

        const data = await res.json();

        if (res.ok) {
            alert("House unreserved successfully.");
            localStorage.removeItem("house_reserved");
            localStorage.removeItem("reserved_house_id");
            window.location.reload(); 
        } else {
            alert(data.error || "Failed to unreserve house.");
        }
    } catch (err) {
        console.error("Unreserve error:", err);
        alert("Error while unreserving.");
    }
});

