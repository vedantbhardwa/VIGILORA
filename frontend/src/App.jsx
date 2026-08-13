import { useEffect, useState } from "react";

function App() {
  const [backendStatus, setBackendStatus] = useState("Checking...");

  useEffect(() => {
    fetch("http://127.0.0.1:8000/health")
      .then((response) => response.json())
      .then((data) => {
        setBackendStatus(data.status);
      })
      .catch(() => {
        setBackendStatus("Backend unavailable");
      });
  }, []);

  return (
    <div>
      <h1>VIGILORA</h1>

      <h2>
        AI-Driven Crime Analytics & Geospatial Visualization Platform
      </h2>

      <p>
        Backend Status:
        <strong> {backendStatus}</strong>
      </p>
    </div>
  );
}

export default App;