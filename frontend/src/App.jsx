import { useEffect, useState } from "react";
import Gallery from "./pages/Gallery";

const API_URL = import.meta.env.VITE_API_URL || "";

function App() {
  const [message, setMessage] = useState("Loading...");

  useEffect(() => {
    fetch(`${API_URL}/api/health`)
      .then((response) => response.json())
      .then((data) => {
        console.log("Backend response:", data);
        setMessage(data.status);
      })
      .catch((error) => {
        console.error("API connection failed:", error);
        setMessage("API connection failed");
      });
  }, []);

  return (
    <div>
      <h1>FastAPI + React</h1>
      <p>Backend status: {message}</p>
      <Gallery />
    </div>
  );
}

export default App;