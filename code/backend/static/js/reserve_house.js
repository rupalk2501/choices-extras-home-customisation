const token = localStorage.getItem("token");
const map = L.map('map').setView([51.505, -0.09], 6); // UK View
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
  attribution: '© OpenStreetMap contributors'
}).addTo(map);

async function fetchHouses() {
  const res = await fetch("/api/houses/available", {
    headers: { Authorization: `Bearer ${token}` }
  });
  const data = await res.json();

  const houseList = document.getElementById("house-list");

  data.houses.forEach(house => {
    const card = document.createElement("div");
    card.className = "card";

    card.innerHTML = `
      <img src="${house.house_image}" />
      <h3>${house.name}</h3>
      <p><strong>Location:</strong> ${house.location}</p>
      <p><strong>Price:</strong> £${house.base_price}</p>
      <button class="reserve-btn" onclick="reserveHouse('${house._id}')">Reserve</button>
    `;

    houseList.appendChild(card);

    // Add marker
    if (house.latitude && house.longitude) {
      const marker = L.marker([house.latitude, house.longitude]).addTo(map);
      marker.bindPopup(`<b>${house.name}</b><br>£${house.base_price}`);
    }
  });
}

async function reserveHouse(houseId) {
  if (!confirm("Are you sure you want to reserve this house?")) return;

  const res = await fetch("/api/houses/reserve", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`
    },
    body: JSON.stringify({ house_id: houseId })
  });

  const data = await res.json();

  if (res.ok) {
    alert("House reserved! Redirecting to customization...");
    window.location.href = `/customize/${houseId}`;
  } else {
    alert(data.error || "Failed to reserve house.");
  }
}

fetchHouses();
