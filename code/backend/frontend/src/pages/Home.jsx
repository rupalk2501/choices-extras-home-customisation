import React from "react";
import { useNavigate } from "react-router-dom";
import "../styles/Home.css";
console.log("Backend API URL:", import.meta.env.VITE_API_URL);
import { useEffect } from "react";
import { login } from "../services/api";

const Home = () => {
    useEffect(() => {
      // Test Login API Call
      login({ email: "buyer@example.com", password: "password123" })
        .then((data) => console.log("Login Success:", data))
        .catch((error) => console.error("Login Failed:", error));
    }, []);
  
    return <h1>Testing API Connection...</h1>;
  };
  
  export default Home;