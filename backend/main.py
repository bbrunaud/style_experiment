from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi import UploadFile, File, HTTPException
from sqlalchemy import text
from database import engine


app = FastAPI(title="My API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://styleexpfrontend.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "Hello from FastAPI!"}


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/db-health")
def db_health():
    with engine.connect() as connection:
        result = connection.execute(text("SELECT version()"))
        return {"database": "connected", "version": result.scalar()}
    

@app.post("/api/wardrobe")
async def upload_wardrobe_item(file: UploadFile = File(...)):

    allowed_types = ["image/jpeg", "image/png", "image/webp"]

    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Only JPEG, PNG, and WebP images are allowed."
        )

    contents = await file.read()

    if not contents:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty."
        )

    max_size = 10 * 1024 * 1024  # 10 MB

    if len(contents) > max_size:
        raise HTTPException(
            status_code=400,
            detail="Image must be smaller than 10 MB."
        )

    return {
        "message": "Image received successfully!",
        "filename": file.filename,
        "content_type": file.content_type,
        "size_bytes": len(contents)
    }