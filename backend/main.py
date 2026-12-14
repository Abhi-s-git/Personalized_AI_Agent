import sys

# Use a consistent COM threading model.
sys.coinit_flags = 2

import asyncio

from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from ai.brain import generate_response
from voice.voice_service import VoiceService



# ========================================
# APPLICATION LIFECYCLE
# ========================================

@asynccontextmanager
async def lifespan(app: FastAPI):

    voice_service = VoiceService()

    app.state.voice_service = voice_service

    greeting_task = asyncio.create_task(
        voice_service.startup()
    )

    try:

        yield

    finally:

        await asyncio.gather(
            greeting_task,
            return_exceptions=True
        )

        await voice_service.shutdown()


# ========================================
# FASTAPI APPLICATION
# ========================================

app = FastAPI(
    title="Agent Charlie API",
    description="Backend API for Agent Charlie AI Assistant",
    version="1.0.0",
    lifespan=lifespan
)


# ========================================
# CORS CONFIGURATION
# ========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


# ========================================
# REQUEST MODELS
# ========================================

class HistoryMessage(BaseModel):

    role: Literal["user", "assistant"]

    content: str = Field(
        min_length=1,
        max_length=50000
    )


class ChatRequest(BaseModel):

    message: str = Field(
        min_length=1,
        max_length=20000
    )

    history: list[HistoryMessage] = Field(
        default_factory=list,
        max_length=20
    )


# ========================================
# ROOT ENDPOINT
# ========================================

@app.get("/")
async def root():

    return {
        "message": "Welcome to Agent Charlie!",
        "status": "Backend is running"
    }


# ========================================
# HEALTH ENDPOINT
# ========================================

@app.get("/health")
async def health_check():

    return {
        "status": "healthy",
        "application": "Agent Charlie"
    }


# ========================================
# AI CHAT ENDPOINT
# ========================================

@app.post("/chat")
async def chat(request: ChatRequest):

    message = request.message.strip()

    if not message:

        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    history = [
        item.model_dump()
        for item in request.history
    ]

    if sum(len(item["content"]) for item in history) > 100000:

        raise HTTPException(
            status_code=400,
            detail="Conversation context is too large."
        )

    try:

        ai_response = await generate_response(
            user_message=message,
            history=history
        )

        return {
            "user_message": message,
            "response": ai_response
        }

    except Exception:

        raise HTTPException(
            status_code=502,
            detail=(
                "Charlie could not generate a response. "
                "Check the AI service and try again."
            )
        )