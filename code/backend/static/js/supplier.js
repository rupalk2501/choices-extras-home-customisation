async function updateOrderStatus(orderId, supplierName, status) {
    const response = await fetch(`${API_BASE_URL}/orders/update-status`, {
        method: "PUT",
        headers: { "Content-Type": "application/json", "Authorization": "Bearer " + localStorage.getItem("token") },
        body: JSON.stringify({ order_id: orderId, supplier_name: supplierName, status })
    });

    const data = await response.json();
    alert(data.message || data.error);
}


document.getElementById("update-status-form").addEventListener("submit", function (event) {
    event.preventDefault();

    const orderId = document.getElementById("order-id").value;
    const supplierName = document.getElementById("supplier-name").value;
    const status = document.getElementById("status").value;

    const token = localStorage.getItem("token");

    fetch(`${API_BASE_URL}/orders/update-status`, {
        method: "PUT",
        headers: {
            "Authorization": `Bearer ${token}`,
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            order_id: orderId,
            supplier_name: supplierName,
            status: status
        })
    })
    .then(response => response.json())
    .then(data => {
        alert(data.message || "Error updating order status");
        if (data.order) {
            console.log("Updated Order:", data.order);
        }
    })
    .catch(error => console.error("Error updating order status:", error));
});
