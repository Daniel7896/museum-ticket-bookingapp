from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from langdetect import detect, DetectorFactory
import re
import random
import uuid
from datetime import datetime

# Make langdetect deterministic
DetectorFactory.seed = 0

app = FastAPI(
    title="Simple NLP API",
    description="Basic NLP processing with ticket booking functionality",
    version="1.1"
)

# CORS config for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str
    intent: Optional[str] = None
    confidence: Optional[float] = None
    language: Optional[str] = None
    ticket_info: Optional[dict] = None

class SimpleNLP:
    def __init__(self):
        self.number_words = {
            "en": {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10},
            "ta": {"ஒன்று": 1, "இரண்டு": 2, "மூன்று": 3, "நான்கு": 4, "ஐந்து": 5, "ஆறு": 6, "ஏழு": 7, "எட்டு": 8, "ஒன்பது": 9, "பத்து": 10},
            "te": {"ఒక్కటి": 1, "రెండు": 2, "మూడు": 3, "నాలుగు": 4, "అయిదు": 5, "ఆరు": 6, "ఏడు": 7, "ఎనిమిది": 8, "తొమ్మిది": 9, "పది": 10},
            "hi": {"एक": 1, "दो": 2, "तीन": 3, "चार": 4, "पाँच": 5, "छह": 6, "सात": 7, "आठ": 8, "नौ": 9, "दस": 10}
        }

    def extract_numbers(self, text: str, lang: str) -> int:
        # First try to find digits
        digits = re.findall(r'\d+', text)
        if digits:
            num = int(digits[0])
            return min(num, 10)  # Limit to max 10 tickets

        # Then check for number words
        for word, num in self.number_words.get(lang, {}).items():
            if word in text.lower():
                return num

        return 1  # Default to 1 ticket

    def extract_date(self, text: str) -> Optional[str]:
        date_patterns = [
            r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}',  # DD/MM/YY or MM/DD/YYYY
            r'(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]* \d{1,2},? \d{4}',
            r'\d{1,2} (jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*,? \d{4}',
            r'(today|tomorrow|next week)',
            r'\d{1,2}[-/]\d{1,2}'
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group()
        return None

# Initialize NLP processor
nlp = SimpleNLP()

# Enhanced responses with more variations
RESPONSES = {
    "en": {
        "greeting": ["Hello! How can I help you today?", "Hi there! What would you like to know?"],
        "hours": "We're open daily from 9 AM to 5 PM (last entry at 4:30 PM).",
        "exhibits": "Current exhibits:\n- Ancient Egypt\n- Modern Art\n- Space Exploration",
        "tickets": "Ticket prices:\n- Adults: $15\n- Students: $10\n- Children (under 12): Free",
        "book": "How many tickets would you like and for which date? (e.g., '2 tickets for July 15')",
        "cancel": "Please provide your booking reference number to cancel.",
        "book_success": "✅ Booked {count} ticket(s) for {date}\nYour reference: {ref}",
        "cancel_success": "❌ Booking {ref} has been cancelled.",
        "unknown": "I'm not sure I understand. You can ask about:\n- Opening hours\n- Current exhibits\n- Ticket prices\n- Booking tickets"
    },
    "ta": {
        "greeting": ["வணக்கம்! இன்று நான் உங்களுக்கு எவ்வாறு உதவ முடியும்?", "வணக்கம்! நீங்கள் என்ன தெரிந்து கொள்ள விரும்புகிறீர்கள்?"],
        "hours": "நாங்கள் தினசரி காலை 9 மணி முதல் மாலை 5 மணி வரை திறந்திருக்கிறோம் (கடைசி நுழைவு 4:30 மணி).",
        "exhibits": "தற்போதைய காட்சிகள்:\n- பண்டைய எகிப்து\n- நவீன கலை\n- விண்வெளி ஆய்வு",
        "tickets": "டிக்கெட் விலைகள்:\n- பெரியவர்கள்: $15\n- மாணவர்கள்: $10\n- குழந்தைகள் (12 வயதுக்குட்பட்டவர்கள்): இலவசம்",
        "book": "எத்தனை டிக்கெட் வேண்டும் மற்றும் எந்த தேதிக்கு? (எ.கா., 'ஜூலை 15க்கு 2 டிக்கெட்')",
        "cancel": "ரத்து செய்ய உங்கள் பதிவு எண்ணை கொடுங்கள்.",
        "book_success": "✅ {count} டிக்கெட் {date}க்கு பதிவு செய்யப்பட்டது\nஉங்கள் மேற்கோள்: {ref}",
        "unknown": "நான் புரிந்து கொள்ளவில்லை. நீங்கள் கேட்கலாம்:\n- திறப்பு நேரம்\n- தற்போதைய காட்சிகள்\n- டிக்கெட் விலைகள்\n- டிக்கெட் பதிவு"
    },
    # Add similar entries for "te" and "hi"...
}

# Mock database for tickets with enhanced structure
ticket_db = []

@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    user_input = req.message.lower().strip()
    
    try:
        # Detect language with fallback to English
        try:
            lang = detect(user_input)
            if lang not in RESPONSES:
                lang = "en"
        except:
            lang = "en"

        # Initialize response variables
        response_text = RESPONSES[lang]["unknown"]
        detected_intent = "unknown"
        confidence = 0.7  # Base confidence
        ticket_info = None

        # Check for specific intents
        if any(kw in user_input for kw in ["hi", "hello", "hey", "வணக்கம்", "హలో", "नमस्ते"]):
            detected_intent = "greeting"
            response_text = random.choice(RESPONSES[lang]["greeting"])
            confidence = 0.9
            
        elif any(kw in user_input for kw in ["hour", "time", "open", "நேரம்", "సమయం", "समय"]):
            detected_intent = "hours"
            response_text = RESPONSES[lang]["hours"]
            confidence = 0.9
            
        elif any(kw in user_input for kw in ["exhibit", "show", "காட்சி", "ప్రదర్శన", "प्रदर्शनी"]):
            detected_intent = "exhibits"
            response_text = RESPONSES[lang]["exhibits"]
            confidence = 0.9
            
        elif any(kw in user_input for kw in ["ticket", "price", "டிக்கெட்", "టికెట్", "टिकट"]):
            detected_intent = "tickets"
            response_text = RESPONSES[lang]["tickets"]
            confidence = 0.9
            
        # Handle booking flow
        elif any(kw in user_input for kw in ["book", "buy", "புக்க்", "బుక్", "बुक"]):
            detected_intent = "book"
            count = nlp.extract_numbers(user_input, lang)
            date = nlp.extract_date(user_input)
            
            if date:
                ref = f"TKT-{uuid.uuid4().hex[:6].upper()}"
                ticket_info = {
                    "reference": ref,
                    "count": count,
                    "date": date,
                    "language": lang,
                    "timestamp": datetime.now().isoformat()
                }
                ticket_db.append(ticket_info)
                response_text = RESPONSES[lang]["book_success"].format(
                    count=count, date=date, ref=ref
                )
                confidence = 1.0
            else:
                response_text = RESPONSES[lang]["book"]
                confidence = 0.8
                
        # Handle cancellation
        elif any(kw in user_input for kw in ["cancel", "refund", "ரத்து", "రద్దు", "रद्द"]):
            detected_intent = "cancel"
            ref_match = re.search(r'[A-Z]{3}-\w+', user_input.upper())
            if ref_match:
                ref = ref_match.group()
                for ticket in ticket_db:
                    if ticket["reference"] == ref:
                        ticket["status"] = "cancelled"
                        response_text = RESPONSES[lang].get("cancel_success", "").format(ref=ref)
                        confidence = 1.0
                        break
                else:
                    response_text = f"Booking {ref} not found."
                    confidence = 0.5
            else:
                response_text = RESPONSES[lang]["cancel"]
                confidence = 0.8

        return ChatResponse(
            response=response_text,
            intent=detected_intent,
            confidence=round(confidence, 2),
            language=lang,
            ticket_info=ticket_info
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing request: {str(e)}"
        )

@app.get("/tickets")
async def get_tickets():
    """Get all booked tickets (for admin purposes)"""
    return {"tickets": ticket_db}

@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "timestamp": datetime.now().isoformat(),
        "tickets_count": len(ticket_db)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "simple_nlp:app",
        host="http://127.0.0.1:9000",
        port=9000,
        reload=True,
        log_level="info"
    )