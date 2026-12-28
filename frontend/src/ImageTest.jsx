import { useState } from "react";
import { optimizeImage } from "./utils/imageProcessing";

function ImageTest() {
  const [original, setOriginal] = useState(null);
  const [optimized, setOptimized] = useState(null);
  const [error, setError] = useState("");

  async function handleFileChange(event) {
    const file = event.target.files[0];

    if (!file) return;

    try {
      setError("");

      const optimizedFile = await optimizeImage(file);

      setOriginal({
        file,
        url: URL.createObjectURL(file)
      });

      setOptimized({
        file: optimizedFile,
        url: URL.createObjectURL(optimizedFile)
      });

    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div>
      <h1>Image Optimization Test</h1>

      <input
        type="file"
        accept="image/*"
        onChange={handleFileChange}
      />

      {error && <p>{error}</p>}

      {original && optimized && (
        <div style={{ display: "flex", gap: "40px", marginTop: "20px" }}>

          <div>
            <h2>Original</h2>
            <img src={original.url} width="300" alt="Original" />
            <p>Size: {(original.file.size / 1024).toFixed(1)} KB</p>
            <p>
              Dimensions: {original.file.name}
            </p>
          </div>

          <div>
            <h2>Optimized</h2>
            <img src={optimized.url} width="300" alt="Optimized" />
            <p>Size: {(optimized.file.size / 1024).toFixed(1)} KB</p>
            <p>Type: {optimized.file.type}</p>
          </div>

        </div>
      )}
    </div>
  );
}

export default ImageTest;