export async function optimizeImage(
    file,
    maxDimension = 800,
    quality = 0.85
  ) {
    return new Promise((resolve, reject) => {
      const img = new Image();
      const objectUrl = URL.createObjectURL(file);
  
      img.onload = () => {
        URL.revokeObjectURL(objectUrl);
  
        const scale = Math.min(
          1,
          maxDimension / Math.max(img.width, img.height)
        );
  
        const width = Math.round(img.width * scale);
        const height = Math.round(img.height * scale);
  
        const canvas = document.createElement("canvas");
        canvas.width = width;
        canvas.height = height;
  
        const ctx = canvas.getContext("2d"); 

        ctx.drawImage(img, 0, 0, width, height);
  
        canvas.toBlob(
          (blob) => {
            if (!blob) {
              reject(new Error("Image optimization failed"));
              return;
            }
  
            const optimizedFile = new File(
              [blob],
              file.name.replace(/\.[^.]+$/, ".jpg"),
              {
                type: "image/jpeg",
                lastModified: Date.now()
              }
            );
  
            resolve(optimizedFile);
          },
          "image/jpeg",
          quality
        );
      };
  
      img.onerror = () => {
        URL.revokeObjectURL(objectUrl);
        reject(new Error("Could not load image"));
      };
  
      img.src = objectUrl;
    });
  }