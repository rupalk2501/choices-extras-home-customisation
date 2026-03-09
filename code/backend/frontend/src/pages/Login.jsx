import { useState } from "react";
import axios from "axios";
import { useNavigate } from "react-router-dom";
import { jwtDecode } from "jwt-decode";  // ✅ Correct way to import
import "../styles/AuthForm.css";
console.log("Backend API URL:", import.meta.env.VITE_API_URL);

const AuthForm = () => {
    const [isLogin, setIsLogin] = useState(true);
    const navigate = useNavigate();

    return (
        <div className="auth-container">
            <div className="auth-box">
                <h2>{isLogin ? "Login Form" : "Signup Form"}</h2>
                <div className="toggle-buttons">
                    <button className={isLogin ? "active" : ""} onClick={() => setIsLogin(true)}>Login</button>
                    <button className={!isLogin ? "active" : ""} onClick={() => setIsLogin(false)}>Signup</button>
                </div>
                <input type="email" placeholder="Email Address" className="auth-input" />
                <input type="password" placeholder="Password" className="auth-input" />
                {!isLogin && <input type="password" placeholder="Confirm password" className="auth-input" />}
                {!isLogin && (
                    <select className="auth-input">
                        <option value="buyer">Home Buyer</option>
                        <option value="developer">Developer</option>
                        <option value="supplier">Supplier</option>
                    </select>
                )}
                <button className="auth-button">{isLogin ? "Login" : "Signup"}</button>
            </div>
        </div>
    );
};

export default AuthForm;