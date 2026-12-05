from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from ai.brain import generate_response


app = FastAPI(
    title="Agent Charlie API",
    description="Backend API for Agent Charlie AI Assistant",
    version="1.0.0"
)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request model
class ChatRequest(BaseModel):
    message: str


# Root endpoint
@app.get("/")
async def root():

    return {
        "message": "Welcome to Agent Charlie!",
        "status": "Backend is running"
    }


# Health endpoint
@app.get("/health")
async def health_check():

    return {
        "status": "healthy",
        "application": "Agent Charlie"
    }


# AI Chat endpoint
@app.post("/chat")
async def chat(request: ChatRequest):

    ai_response = await generate_response(request.message)

    return {
        "user_message": request.message,
        "response": ai_response
    }