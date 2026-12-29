import uuid
from dotenv import load_dotenv, find_dotenv
load_dotenv(find_dotenv())

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi import UploadFile, File, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from database import engine
from supabase_client import supabase

from database import get_db
from models import WardrobeItem

DEMO_USER_ID = uuid.UUID(
    "00000000-0000-0000-0000-000000000001"
)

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
async def upload_wardrobe_item(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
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

    extension = {
        "image/jpeg": "jpg",
        "image/png": "png",
        "image/webp": "webp"
    }[file.content_type]

    file_path = f"{DEMO_USER_ID}/{uuid.uuid4()}.{extension}"

    try:
        # 1. Upload image to Supabase Storage
        supabase.storage.from_("style_exp_bucket").upload(
            path=file_path,
            file=contents,
            file_options={
                "content-type": file.content_type,
                "upsert": "false"
            }
        )

        # 2. Create database record
        item = WardrobeItem(
            user_id=DEMO_USER_ID,
            category="uncategorized",
            image_path=file_path
        )

        db.add(item)
        db.commit()
        db.refresh(item)

        # 3. Return the saved record
        return {
            "id": str(item.id),
            "user_id": str(item.user_id),
            "image_path": item.image_path,
            "category": item.category
        }

    except Exception:
        db.rollback()

        # If the database operation failed, try to remove
        # the image we already uploaded.
        try:
            supabase.storage.from_("style_exp_bucket").remove(
                [file_path]
            )
        except Exception:
            pass

        raise HTTPException(
            status_code=500,
            detail="Could not save wardrobe item."
        )
    

@app.get("/api/wardrobe")
async def get_wardrobe_items(
    db: Session = Depends(get_db)
):
    try:
        items = (
            db.query(WardrobeItem)
            .filter(WardrobeItem.user_id == DEMO_USER_ID)
            .order_by(WardrobeItem.created_at.desc())
            .all()
        )

        result = []

        for item in items:
            image_data = supabase.storage.from_("style_exp_bucket").create_signed_url(
                path=item.image_path,
                expires_in=3600
            )

            result.append({
                "id": str(item.id),
                "user_id": str(item.user_id),
                "category": item.category,
                "image_path": item.image_path,
                "signed_url": image_data["signedURL"],
                "created_at": item.created_at.isoformat()
            })

        return result

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve wardrobe items."
        )
    
    
@app.get("/api/wardrobe/image/{image_path:path  }")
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
    

@app.delete("/api/wardrobe/{item_id}")
def delete_wardrobe_item(item_id: uuid.UUID, db: Session = Depends(get_db)):

    item = db.query(WardrobeItem).filter(
        WardrobeItem.id == item_id,
        WardrobeItem.user_id == DEMO_USER_ID
    ).first()

    if not item:
        raise HTTPException(
            status_code=404,
            detail="Wardrobe item not found."
        )

    try:
        # Delete image from Supabase Storage
        supabase.storage.from_("style_exp_bucket").remove(
            [item.image_path]
        )

        # Delete database record
        db.delete(item)
        db.commit()

        return {"message": "Wardrobe item deleted successfully."}

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Could not delete wardrobe item: {str(e)}"
        )