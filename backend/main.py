from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


# Initialize FastAPI application
app = FastAPI(
    title="Agent Charlie API",
    description="Backend API for Agent Charlie AI Assistant",
    version="1.0.0"
)


# Allow communication with Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "Welcome to Agent Charlie!",
        "status": "Backend is running"
    }


# Health check endpoint
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "application": "Agent Charlie"
    }