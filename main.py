from fastapi import FastAPI
from src.api.routes.raides import router as rides_router

app = FastAPI(title="RideFlow AI")

app.include_router(rides_router)

@app.get("/")
def home():
    return {"message": "RideFlow AI backend is running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}