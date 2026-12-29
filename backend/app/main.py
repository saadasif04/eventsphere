
from fastapi import FastAPI
from app.api.events import router as events_router

app = FastAPI(
    title="EventSphere API",
    description="Backend API for the EventSphere event booking platform",
    version="1.0.0",
)

app.include_router(events_router, prefix="/api")

@app.get("/")
def root():
    return {
        "message": "Welcome to EventSphere API"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "EventSphere API"
    }
    