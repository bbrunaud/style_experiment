const API_URL = import.meta.env.VITE_API_URL || "";

export async function uploadWardrobeImage(file) {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_URL}/api/wardrobe`, {
    method: "POST",
    body: formData
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Image upload failed.");
  }

  return response.json();
}

export async function getWardrobeItems() {
    const response = await fetch(`${API_URL}/api/wardrobe`);
  
    if (!response.ok) {
      throw new Error("Could not retrieve wardrobe items.");
    }
  
    return response.json();
  }