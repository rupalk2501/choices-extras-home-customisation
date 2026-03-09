import { useState } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";

const Signup = () => {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState("Home Buyer"); // Default role
  const [error, setError] = useState("");
  const navigate = useNavigate();

  const handleSignup = async (e) => {
    e.preventDefault();
    setError("");

    try {
      const response = await axios.post("http://127.0.0.1:5000/auth/signup", {
        email,
        password,
        role, // Send selected role to backend
      });

      if (response.data.message) {
        alert("Signup successful! Please log in.");
        navigate("/login");
      }
    } catch (err) {
      setError(err.response?.data?.error || "Signup failed. Try again.");
    }
  };

  return (
    <div className="auth-container">
      <h2>Sign Up</h2>
      {error && <p className="error">{error}</p>}
      
      <form onSubmit={handleSignup}>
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

        {/* Role Selection Dropdown */}
        <select value={role} onChange={(e) => setRole(e.target.value)}>
          <option value="Home Buyer">Home Buyer</option>
          <option value="Developer">Developer</option>
          <option value="Supplier">Supplier</option>
          <option value="Admin">Admin</option>
        </select>

        <button type="submit">Sign Up</button>
      </form>

      <p>Already have an account? <a href="/login">Login</a></p>
    </div>
  );
};

export default Signup;
