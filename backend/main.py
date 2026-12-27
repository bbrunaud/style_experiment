from fastapi import FastAPI

app = FastAPI(title="My API")


@app.get("/")
def root():
    return {"message": "Hello from FastAPI!"}


@app.get("/api/health")
def health():
    return {"status": "ok"}