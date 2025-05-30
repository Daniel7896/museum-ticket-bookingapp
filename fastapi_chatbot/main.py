from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime
import google.generativeai as genai
import os
import logging

# Initialize FastAPI
app = FastAPI(title="Museum Chatbot API", version="1.0.0")

# Logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("museum_chatbot")

# CORS (allow all origins for development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load Gemini key & model
api_key = os.getenv("GEMINI_API_KEY", "AIzaSyAu5JYMFbmqA4f75ME1hg5y3I64Hln7LKc")
genai.configure(api_key=api_key)
model = genai.GenerativeModel("gemini-2.0-flash")

# Pydantic request model
class ChatRequest(BaseModel):
    message: str
    language: str = "English"

# Health check
@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

# Chat endpoint
@app.post("/chat/send_message")
async def send_message(req: ChatRequest):
    msg = req.message.strip()
    lang = req.language.strip()

    if not msg:
        raise HTTPException(400, "Message cannot be empty")
    if len(msg) > 1000:
        raise HTTPException(400, "Message too long")

    logger.info(f"Received message: {msg[:50]}... in {lang}")

    prompt = (
        f"You are a friendly museum-ticketing assistant. "
        f"Help users book tickets, gather date, count, and special requests. "
        f"Redirect unrelated queries back to booking. "
        f"Respond in {lang}.\n\nUser: {msg}"
    )

    try:
        resp = model.generate_content(prompt)
        text = getattr(resp, "text", "").strip()
        if not text:
            text = "Sorry, I didn’t quite catch that—could you rephrase?"
    except Exception as e:
        logger.error(f"Gemini error: {e}")
        text = "I’m experiencing a technical issue. Please try again shortly."

    return {"response": text}
