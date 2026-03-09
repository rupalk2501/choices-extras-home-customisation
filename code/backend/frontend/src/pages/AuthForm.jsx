import { useState } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import { jwtDecode } from "jwt-decode";
import "../styles/AuthForm.css"; // Import styles

const AuthForm = () => {
    const [isLogin, setIsLogin] = useState(true);
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [confirmPassword, setConfirmPassword] = useState("");
    const [role, setRole] = useState("buyer"); // Default role is "buyer"
    const navigate = useNavigate();
  
    const handleSubmit = async (e) => {
      e.preventDefault();
  
      if (!isLogin && password !== confirmPassword) {
        alert("Passwords do not match!");
        return;
      }
  
      const userData = { email, password };
      if (!isLogin) userData.role = role; // Add role for signup
  
      try {
        if (isLogin) {
          const response = await login(userData);
          localStorage.setItem("token", response.token);
          localStorage.setItem("role", response.role);
          navigateToDashboard(response.role);
        } else {
          await register(userData);
          alert("Registration successful! Please log in.");
          setIsLogin(true); // Switch to login after registration
        }
      } catch (error) {
        console.error("Error:", error);
        alert("Failed to process request");
      }
    };
  
    const navigateToDashboard = (role) => {
      if (role === "buyer") navigate("/buyer-dashboard");
      else if (role === "developer") navigate("/developer-dashboard");
      else if (role === "supplier") navigate("/supplier-dashboard");
    };
  
    return (
      <div className="auth-container">
        <h2>{isLogin ? "Login Form" : "Signup Form"}</h2>
        <div className="toggle-buttons">
          <button
            className={isLogin ? "active" : ""}
            onClick={() => setIsLogin(true)}
          >
            Login
          </button>
          <button
            className={!isLogin ? "active" : ""}
            onClick={() => setIsLogin(false)}
          >
            Signup
          </button>
        </div>
  
        <form onSubmit={handleSubmit}>
          <input
            type="email"
            placeholder="Email Address"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
          {!isLogin && (
            <>
              <input
                type="password"
                placeholder="Confirm Password"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                required
              />
              <select value={role} onChange={(e) => setRole(e.target.value)}>
                <option value="buyer">Buyer</option>
                <option value="developer">Developer</option>
                <option value="supplier">Supplier</option>
              </select>
            </>
          )}
          <button type="submit">{isLogin ? "Login" : "Signup"}</button>
        </form>
      </div>
    );
  };
  
  export default AuthForm;
  