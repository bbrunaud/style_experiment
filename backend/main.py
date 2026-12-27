from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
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