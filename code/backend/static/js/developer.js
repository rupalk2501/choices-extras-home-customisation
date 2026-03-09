document.addEventListener("DOMContentLoaded", async () => {
    const response = await fetch(`${API_BASE_URL}/selected-choices/reserved-houses`, {
        headers: { "Authorization": "Bearer " + localStorage.getItem("token") }
    });

    const data = await response.json();

    let reservedHousesContainer = document.getElementById("reserved-houses");
    data.reserved_houses.forEach(entry => {
        let houseElement = document.createElement("div");
        houseElement.innerHTML = `
            <h3>${entry.house.name}</h3>
            <p>Buyer: ${entry.buyer_email}</p>
            <p>Location: ${entry.house.location}</p>
        `;
        reservedHousesContainer.appendChild(houseElement);
    });
});
