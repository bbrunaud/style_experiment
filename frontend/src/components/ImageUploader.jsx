import { useEffect, useState } from "react";
import { optimizeImage } from "../utils/imageProcessing";
import { uploadWardrobeImage } from "../services/wardrobeService";

function ImageUploader({ onUploadComplete }) {
  const [optimizedFile, setOptimizedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");
  const [uploading, setUploading] = useState(false);

  useEffect(() => {
    return () => {
      if (previewUrl) {
        URL.revokeObjectURL(previewUrl);
      }
    };
  }, [previewUrl]);

  async function handleFileChange(event) {
    const file = event.target.files[0];

    if (!file) return;

    setError("");
    setStatus("");

    try {
      const optimized = await optimizeImage(file);

      setOptimizedFile(optimized);
      setPreviewUrl(URL.createObjectURL(optimized));
      setStatus("Image optimized successfully!");
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleUpload() {
    if (!optimizedFile) return;

    setUploading(true);
    setError("");
    setStatus("Uploading...");

    try {
      const uploadData = await uploadWardrobeImage(optimizedFile);

      onUploadComplete();

      setStatus("Upload successful!");
      setOptimizedFile(null);
      setPreviewUrl(null);
    } catch (err) {
      setError(err.message);
      setStatus("");
    } finally {
      setUploading(false);
    }
  }

  return (
    <section>
      <h2>Add clothing item</h2>

      <input
        type="file"
        accept="image/jpeg,image/png,image/webp"
        onChange={handleFileChange}
      />

      {previewUrl && (
        <div>
          <img
            src={previewUrl}
            alt="Optimized preview"
            style={{ maxWidth: "250px" }}
          />

          <p>
            {(optimizedFile.size / 1024).toFixed(1)} KB
          </p>

          <button onClick={handleUpload} disabled={uploading}>
            {uploading ? "Uploading..." : "Upload photo"}
          </button>
        </div>
      )}

      {status && <p>{status}</p>}
      {error && <p style={{ color: "red" }}>{error}</p>}
    </section>
  );
}

export default ImageUploader;