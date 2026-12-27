import { useEffect, useState } from "react";

function App() {
  const [message, setMessage] = useState("Loading...");

  useEffect(() => {
    fetch("/api/health")
      .then((response) => response.json())
      .then((data) => setMessage(data.status))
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