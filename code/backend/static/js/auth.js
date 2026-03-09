document.addEventListener("DOMContentLoaded", () => {
    const loginForm = document.getElementById("login-form");

    if (loginForm) {
        loginForm.addEventListener("submit", async (event) => {
            event.preventDefault();

            const email = document.getElementById("email").value;
            const password = document.getElementById("password").value;

            try {
                const response = await fetch("http://127.0.0.1:5000/auth/login", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ email, password }),
                });

                const data = await response.json();
                console.log("Login Response:", data);

                if (response.ok) {
                    if (!data.token || !data.user || !data.user.role) {
                        alert("Invalid response from server.");
                        return;
                    }

                    // Store token and role correctly
                    localStorage.setItem("token", data.token.trim()); 
                    localStorage.setItem("role", data.user.role); 
                    localStorage.setItem("name", data.user.name || "User");

                    console.log("Stored Role:", localStorage.getItem("role"));
                    console.log("Stored Token:", localStorage.getItem("token"));
                    console.log("Stored Name:", localStorage.getItem("name"));

                    // Redirect based on role
                    let role = data.user.role;
                    let redirectPage = {
                        "Home Buyer": "buyer-dashboard.html",
                        "Developer": "developer-dashboard.html",
                        "Supplier": "supplier-dashboard.html",
                        "Admin": "admin-dashboard.html"
                    }[role];

                    if (redirectPage) {
                        console.log("Redirecting to:", redirectPage);
                        window.location.href = redirectPage;
                    } else {
                        alert("Unknown role. Contact admin.");
                    }
                } else {
                    alert(data.error || "Login failed! Please try again.");
                }
            } catch (error) {
                console.error("Login Error:", error);
                alert("Network error! Check backend connection.");
            }
        });
    }
});



//  SIGNUP FUNCTIONALITY
document.addEventListener("DOMContentLoaded", () => {
    const signupForm = document.getElementById("signup-form");

    if (signupForm) {
        signupForm.addEventListener("submit", async (event) => {
            event.preventDefault();

            const name = document.getElementById("name").value.trim();
            const email = document.getElementById("email").value.trim();
            const password = document.getElementById("password").value;
            let role = document.getElementById("role").value.trim();

            //  Convert "buyer" to "Home Buyer" to match MongoDB
            if (role.toLowerCase() === "buyer") {
                role = "Home Buyer";
            }

            try {
                const response = await fetch("http://127.0.0.1:5000/auth/signup", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ name, email, password, role }),
                });

                const data = await response.json();

                if (response.ok) {
                    alert("Signup successful! Please login.");
                    window.location.href = "login.html";
                } else {
                    alert(data.error || "Signup failed! Try again.");
                }
            } catch (error) {
                console.error("Signup Error:", error);
                alert("Network error! Check backend connection.");
            }
        });
    }
});
