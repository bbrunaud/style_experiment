import uuid
from dotenv import load_dotenv, find_dotenv
load_dotenv(find_dotenv())

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi import UploadFile, File, HTTPException
from sqlalchemy import text
from database import engine
from supabase_client import supabase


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

    max_size = 10 * 1024 * 1024

    if len(contents) > max_size:
        raise HTTPException(
            status_code=400,
            detail="Image must be smaller than 10 MB."
        )

    # Generate a unique filename
    extension = {
        "image/jpeg": "jpg",
        "image/png": "png",
        "image/webp": "webp"
    }[file.content_type]

    file_path = f"{uuid.uuid4()}.{extension}"

    try:
        result = supabase.storage.from_("style_exp_bucket").upload(
            path=file_path,
            file=contents,
            file_options={
                "content-type": file.content_type,
                "upsert": "false"
            }
        )

        return {
            "message": "Image uploaded successfully!",
            "image_path": file_path
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Storage upload failed: {str(e)}"
        )
    

@app.get("/api/wardrobe/image/{image_path}")
async def get_wardrobe_image_url(image_path: str):

    try:
        result = supabase.storage.from_("style_exp_bucket").create_signed_url(
            path=image_path,
            expires_in=3600
        )

        return {
            "image_path": image_path,
            "signed_url": result["signedURL"]
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Could not generate signed URL: {str(e)}"
        )