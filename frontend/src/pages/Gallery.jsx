import { useCallback, useEffect, useState } from "react";

import ImageUploader from "../components/ImageUploader";
import { getWardrobeItems, deleteWardrobeItem } from "../services/wardrobeService";

function Gallery() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadItems = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const data = await getWardrobeItems();
      setItems(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadItems();
  }, [loadItems]);

  async function handleUploadComplete() {
    await loadItems();
  }

  async function handleDelete(itemId) {

    if (!window.confirm("Delete this wardrobe item?")) {
      return;
    }

    try {
      setError("");

      await deleteWardrobeItem(itemId);

      setItems((currentItems) =>
        currentItems.filter((item) => item.id !== itemId)
      );

    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <main>
      <h1>My Wardrobe</h1>

      <ImageUploader onUploadComplete={handleUploadComplete} />

      <hr />

      <h2>Gallery</h2>

      {loading && <p>Loading wardrobe...</p>}

      {error && <p style={{ color: "red" }}>{error}</p>}

      {!loading && !error && items.length === 0 && (
        <p>Your wardrobe is empty. Upload your first item!</p>
      )}

      {!loading && !error && (
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fill, minmax(180px, 1fr))",
            gap: "20px"
          }}
        >
          {items.map((item) => (
            <div key={item.id}>
              <img
                src={item.signed_url}
                alt="Clothing item"
                style={{
                  width: "100%",
                  borderRadius: "8px"
                }}
              />

              <button
                onClick={() => handleDelete(item.id)}
              >
                Delete
              </button>
              
            </div>
          ))}
        </div>
      )}
    </main>
  );
}

export default Gallery;