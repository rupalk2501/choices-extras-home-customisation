import "./styles/global.css";  // ✅ Import Global CSS
import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";
import "./index.css";  // Keep existing styles

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
