import { useEffect, useState } from "react";

const API_URL = import.meta.env.VITE_API_URL || "";


function App() {
  const [message, setMessage] = useState("Loading...");

  useEffect(() => {
    fetch(`${API_URL}/api/health`)
        .then((response) => response.json())
        .then((data) => console.log(data))
        .catch(() => setMessage("API connection failed"));
  }, []);

  return (
    <div>
      <h1>FastAPI + React</h1>
      <p>Backend status: {message}</p>
    </div>
  );
}

export default App;