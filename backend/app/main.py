
from fastapi import FastAPI
from app.api import events, users

app = FastAPI(
    title="EventSphere API",
    description="Backend API for the EventSphere event booking platform",
    version="1.0.0",
)

app.include_router(events.router, prefix="/api")
app.include_router(users.router, prefix="/api")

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
    