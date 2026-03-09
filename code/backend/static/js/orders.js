document.addEventListener("DOMContentLoaded", () => {
  const role = localStorage.getItem("role");
  if (!role) {
    alert("Unauthorized! Please log in.");
    window.location.href = "login.html";
    return;
  }

  fetchOrders(role);
});

function viewOrderDetails(orderId) {
  document.getElementById("spinner-overlay").style.display = "flex";
  setTimeout(() => {
    localStorage.setItem("selected_order_id", orderId);
    window.location.href = `order-details.html?id=${orderId}`;
  }, 500);
}

async function fetchOrders(role) {
  const token = localStorage.getItem("token");
  if (!token) {
    alert("Unauthorized! Token missing.");
    window.location.href = "login.html";
    return;
  }

  let endpoint = "";
  switch (role) {
    case "Developer":
      endpoint = `${API_BASE_URL}/orders/track`;
      break;
    case "Supplier":
      endpoint = `${API_BASE_URL}/orders/supplier-orders`;
      break;
    case "Home Buyer":
      endpoint = `${API_BASE_URL}/orders/my-orders`;
      break;
    default:
      alert("Unauthorized role.");
      return;
  }

  try {
    const response = await fetch(endpoint, {
      method: "GET",
      headers: {
        Authorization: `Bearer ${token}`
      }
    });

    const data = await response.json();
    console.log("Supplier Orders Response:", data);

    const ordersTable = document.getElementById("orders-table-body");
    const orders = data.orders || data;
    ordersTable.innerHTML = "";

    const tableHead = document.querySelector("thead tr");

    if (role === "Developer") {
      tableHead.innerHTML = `
        <th>Order ID</th>
        <th>Buyer Name</th>
        <th>Order</th>
        <th>Total Cost</th>
        <th>Invoice</th>
      `;
    } else if (role === "Supplier") {
      tableHead.innerHTML = `
        <th>Order ID</th>
        <th>Order</th>
        <th>Total Cost</th>
        <th>Invoice</th>
      `;
    } else {
      tableHead.innerHTML = `
        <th>Order ID</th>
        <th>House</th>
        <th>Order</th>
        <th>Total Cost</th>
        <th>Invoice</th>
      `;
    }

    if (response.ok && Array.isArray(orders) && orders.length > 0) {
      orders.forEach(order => {
        const row = document.createElement("tr");

        // Order ID
        const orderIdCell = document.createElement("td");
        orderIdCell.textContent = order.order_id || "N/A";
        orderIdCell.style.textAlign = "center";
        row.appendChild(orderIdCell);

        // Buyer Name or House or Skip
        if (role === "Developer") {
          const buyerCell = document.createElement("td");
          buyerCell.textContent = order.buyer_name || "N/A";
          buyerCell.style.textAlign = "center";
          row.appendChild(buyerCell);
        } else if (role === "Home Buyer") {
          const houseCell = document.createElement("td");
          if (order.house && order.house_id) {
            houseCell.innerHTML = `<a href="house-detail.html?id=${order.house_id}" style="color: #7f5af0; text-decoration: underline;">${order.house}</a>`;
          } else {
            houseCell.textContent = "N/A";
          }
          houseCell.style.textAlign = "center";
          row.appendChild(houseCell);
        }
        // Supplier skips this field

        // View Order Button
        const orderCell = document.createElement("td");
        orderCell.innerHTML = `
          <button onclick="viewOrderDetails('${order.order_id}')" style="
            background-color: #7f5af0;
            color: white;
            padding: 6px 12px;
            border-radius: 5px;
            border: none;
            font-weight: 600;
            cursor: pointer;
          ">View Details</button>
        `;
        orderCell.style.textAlign = "center";
        row.appendChild(orderCell);

        // Total Cost
        const totalCostCell = document.createElement("td");
        totalCostCell.textContent = `£${(order.total_cost || 0).toLocaleString()}`;
        totalCostCell.style.textAlign = "center";
        row.appendChild(totalCostCell);

        // Invoice Download
        const invoiceCell = document.createElement("td");
        invoiceCell.innerHTML = `
          <a href="/orders/invoice/${order.order_id}" target="_blank" style="
            padding: 6px 12px;
            background-color: #4CAF50;
            color: white;
            text-decoration: none;
            border-radius: 5px;
            font-size: 0.9rem;
          ">Download</a>
        `;
        invoiceCell.style.textAlign = "center";
        row.appendChild(invoiceCell);

        ordersTable.appendChild(row);
      });
    } else {
      ordersTable.innerHTML = `<tr><td colspan="5" style="text-align:center;">No orders found</td></tr>`;
    }
  } catch (error) {
    console.error("Error fetching orders:", error);
    alert("Failed to load orders.");
  }
}
