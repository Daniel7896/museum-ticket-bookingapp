from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from langdetect import detect, DetectorFactory
import re, uuid
from datetime import datetime
from difflib import get_close_matches

# Make langdetect deterministic
DetectorFactory.seed = 0

app = FastAPI(
    title="NLP Chatbot API",
    description="Rule-based NLP chatbot for museum ticket booking",
    version="1.0"
)

# CORS config for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

# Models
class ChatRequest(BaseModel):
    message: str
    user_id: Optional[int] = None
    language: Optional[str] = "en"
    museum_slug: Optional[str] = "louvre"  # Added for SaaS multi-tenancy

class ChatResponse(BaseModel):
    response: str
    intent: Optional[str] = None
    confidence: Optional[float] = None
    language: Optional[str] = None
    ticket_info: Optional[dict] = None


# ─────────────────────────────────────────────
# FUZZY MATCH HELPER
# ─────────────────────────────────────────────
def fuzzy_match(word: str, keyword_list: list, cutoff: float = 0.75) -> bool:
    """
    Returns True if `word` closely matches any keyword in the list.
    Handles typos like 'helo', 'bokk', 'tciket', etc.
    """
    return bool(get_close_matches(word, keyword_list, n=1, cutoff=cutoff))

def tokens(text: str) -> list:
    """Split input into lowercase word tokens."""
    return re.findall(r"[\w']+", text.lower())


# ─────────────────────────────────────────────
# KEYWORD BANKS (exact + common typos/variants)
# ─────────────────────────────────────────────

GREETING_KEYWORDS = [
    # English (including poor spelling)
    "hi", "hello", "hey", "helo", "hii", "hiii", "hai", "helo", "hllo",
    "good morning", "good evening", "good afternoon", "gm", "howdy",
    "sup", "wassup", "whatsup", "greetings",
    # Hindi (transliterated)
    "namaste", "namaskar", "pranam", "namasthe", "namaskar", "nmaste",
    # Tamil (transliterated)
    "vanakkam", "vanakam", "vanakam", "vanakkam",
    # Telugu (transliterated)
    "namaskaram", "bagunara", "meeru", "namskaram",
]

BOOKING_KEYWORDS = [
    # English (including poor spelling)
    "book", "buy", "ticket", "tickets", "reserve", "purchase",
    "bokk", "buk", "tciket", "tiket", "tikect", "tickt", "tcket",
    "booking", "boking", "buking", "resrve", "purchse",
    "seat", "seats", "entry", "pass", "visit", "entr",
    "i want", "i need", "give me", "get me", "i wnt", "i ned",
    "museum", "musem", "musuem",
    # Hindi
    "टिकट", "बुक", "खरीदो", "tikat", "tikkat", "book karo", "ticket chahiye",
    "chahiye", "chahie", "lena", "dena",
    # Tamil
    "டிக்கெட்", "புக்", "ticket", "vendum", "vendam", "venum",
    # Telugu
    "టిక్కెట్", "బుక్", "కొనండి", "ticket", "kavali", "ivvandi",
]

CANCEL_KEYWORDS = [
    "cancel", "cancle", "cancell", "cncel", "stop", "dont want",
    "don't want", "no need", "not need", "nahi chahiye", "வேண்டாம்", "వద్దు",
]

INFO_KEYWORDS = [
    "time", "timings", "open", "close", "hour", "hours", "when", "wen",
    "price", "cost", "fee", "how much", "howmuch", "rate",
    "where", "location", "address", "adress", "place",
    "what", "info", "information", "details", "tel me", "tell me",
]


# ─────────────────────────────────────────────
# MULTILINGUAL RESPONSES
# ─────────────────────────────────────────────

RESPONSES = {
    "greeting": {
        "en": "👋 Hello! How can I help you with museum tickets today?",
        "hi": "👋 नमस्ते! मैं आज आपकी संग्रहालय टिकट के लिए कैसे मदद कर सकता हूँ?",
        "ta": "👋 வணக்கம்! இன்று அருங்காட்சியக டிக்கெட்டுகளுக்கு நான் எப்படி உதவலாம்?",
        "te": "👋 నమస్కారం! ఈరోజు మ్యూజియం టిక్కెట్లకు నేను మీకు ఎలా సహాయపడగలను?",
    },
    "booking_success": {
        "en": "✅ Booked {count} ticket(s) for {date}. Your reference: {ref}",
        "hi": "✅ {date} के लिए {count} टिकट बुक हो गई। आपका रेफरेंस: {ref}",
        "ta": "✅ {date} க்கு {count} டிக்கெட்(கள்) பதிவு செய்யப்பட்டன. உங்கள் குறிப்பு: {ref}",
        "te": "✅ {date} కోసం {count} టిక్కెట్(లు) బుక్ చేయబడ్డాయి. మీ రిఫరెన్స్: {ref}",
    },
    "missing_date": {
        "en": "📅 Please tell me the date too! Example: '2 tickets for July 20'",
        "hi": "📅 कृपया तारीख भी बताएं! उदाहरण: 'जुलाई 20 के लिए 2 टिकट'",
        "ta": "📅 தேதியும் சொல்லுங்கள்! உதாரணம்: 'ஜூலை 20க்கு 2 டிக்கெட்'",
        "te": "📅 తేదీ కూడా చెప్పండి! ఉదాహరణ: 'జూలై 20 కు 2 టిక్కెట్లు'",
    },
    "info": {
        "en": (
            "ℹ️ Museum Info:\n"
            "🕐 Timings: 9 AM – 6 PM (Mon–Sat), Closed on Sunday\n"
            "💰 Entry: ₹50 (Adults), ₹20 (Children)\n"
            "📍 Location: Museum Road, City Center"
        ),
        "hi": (
            "ℹ️ संग्रहालय जानकारी:\n"
            "🕐 समय: सुबह 9 – शाम 6 (सोम–शनि), रविवार बंद\n"
            "💰 प्रवेश: ₹50 (वयस्क), ₹20 (बच्चे)\n"
            "📍 स्थान: म्यूजियम रोड, सिटी सेंटर"
        ),
        "ta": (
            "ℹ️ அருங்காட்சியக தகவல்:\n"
            "🕐 நேரம்: காலை 9 – மாலை 6 (திங்கள்–சனி), ஞாயிறு மூடல்\n"
            "💰 நுழைவு: ₹50 (பெரியவர்), ₹20 (குழந்தைகள்)\n"
            "📍 இடம்: மியூசியம் ரோடு, சிட்டி சென்டர்"
        ),
        "te": (
            "ℹ️ మ్యూజియం సమాచారం:\n"
            "🕐 సమయం: ఉదయం 9 – సాయంత్రం 6 (సోమ–శని), ఆదివారం మూసివుంటుంది\n"
            "💰 ప్రవేశం: ₹50 (పెద్దలు), ₹20 (పిల్లలు)\n"
            "📍 స్థానం: మ్యూజియం రోడ్, సిటీ సెంటర్"
        ),
    },
    "cancel": {
        "en": "❌ Cancellation support is coming soon! Call us at 1800-XXX-XXXX.",
        "hi": "❌ रद्दीकरण सहायता जल्द आ रही है! 1800-XXX-XXXX पर कॉल करें।",
        "ta": "❌ ரத்து செய்வதற்கான ஆதரவு விரைவில் வரும்! 1800-XXX-XXXX என்ற எண்ணில் அழைக்கவும்.",
        "te": "❌ రద్దు మద్దతు త్వరలో వస్తుంది! 1800-XXX-XXXX కి కాల్ చేయండి.",
    },
    "fallback": {
        "en": (
            "🤖 Sorry, I didn't quite get that!\n"
            "You can ask me:\n"
            "• Book tickets → 'I want 2 tickets for July 20'\n"
            "• Museum info → 'What are the timings?'\n"
            "• Greet → 'Hello'"
        ),
        "hi": (
            "🤖 माफ़ करें, समझ नहीं आया!\n"
            "आप पूछ सकते हैं:\n"
            "• टिकट बुक करें → 'जुलाई 20 के लिए 2 टिकट चाहिए'\n"
            "• जानकारी → 'समय क्या है?'\n"
            "• नमस्ते → 'नमस्ते'"
        ),
        "ta": (
            "🤖 மன்னிக்கவும், புரியவில்லை!\n"
            "நீங்கள் கேட்கலாம்:\n"
            "• டிக்கெட் → 'ஜூலை 20க்கு 2 டிக்கெட் வேணும்'\n"
            "• தகவல் → 'நேரம் என்ன?'\n"
            "• வணக்கம் → 'வணக்கம்'"
        ),
        "te": (
            "🤖 క్షమించండి, అర్థం కాలేదు!\n"
            "మీరు అడగవచ్చు:\n"
            "• టిక్కెట్ → 'జూలై 20 కు 2 టిక్కెట్లు కావాలి'\n"
            "• సమాచారం → 'సమయం ఏమిటి?'\n"
            "• నమస్కారం → 'నమస్కారం'"
        ),
    },
}


# ─────────────────────────────────────────────
# SIMPLE NLP PROCESSOR
# ─────────────────────────────────────────────

class SimpleNLP:
    def __init__(self):
        self.number_words = {
            "en": {
                "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
                "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10
            },
            "ta": {
                # Native Tamil script
                "ஒன்று": 1, "இரண்டு": 2, "மூன்று": 3, "நான்கு": 4, "ஐந்து": 5,
                "ஆறு": 6, "ஏழு": 7, "எட்டு": 8, "ஒன்பது": 9, "பத்து": 10,
                # Transliterated Tamil
                "onru": 1, "irandu": 2, "moonru": 3, "naangu": 4, "aindhu": 5,
                "aaru": 6, "ezhu": 7, "ettu": 8, "onbathu": 9, "pathu": 10,
            },
            "hi": {
                # Native Hindi script
                "एक": 1, "दो": 2, "तीन": 3, "चार": 4, "पाँच": 5,
                "छह": 6, "सात": 7, "आठ": 8, "नौ": 9, "दस": 10,
                # Transliterated Hindi
                "ek": 1, "do": 2, "teen": 3, "char": 4, "paanch": 5,
                "chhe": 6, "saat": 7, "aath": 8, "nau": 9, "das": 10,
            },
            "te": {
                # Transliterated Telugu
                "okati": 1, "rendu": 2, "mudu": 3, "nalugu": 4, "aidu": 5,
                "aaru": 6, "edu": 7, "enimidi": 8, "tommidi": 9, "padi": 10,
            },
        }

    def extract_numbers(self, text: str, lang: str) -> int:
        # First try digit extraction
        digits = re.findall(r'\d+', text)
        if digits:
            return min(int(digits[0]), 10)
        # Then try word-number matching for detected language
        for word, num in self.number_words.get(lang, {}).items():
            if word in text.lower():
                return num
        # Fallback: try English numbers regardless of language
        for word, num in self.number_words["en"].items():
            if word in text.lower():
                return num
        return 1

    def extract_date(self, text: str) -> Optional[str]:
        date_patterns = [
            r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}',
            r'(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]* \d{1,2},? \d{4}',
            r'\d{1,2} (jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*,? \d{4}',
            r'(today|tomorrow|next week|aaj|kal|இன்று|நாளை|ఈరోజు|రేపు)',
        ]
        for pattern in date_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group()
        return None

    def detect_intent(self, text: str) -> tuple[str, float]:
        """
        Returns (intent, confidence).
        Uses both exact substring matching AND fuzzy token matching
        so poor/broken English is handled gracefully.
        """
        word_list = tokens(text)

        # ── Greeting check ──────────────────────────────
        # Exact match first
        if any(kw in text.lower() for kw in GREETING_KEYWORDS):
            return "greeting", 0.95
        # Fuzzy match on each token
        if any(fuzzy_match(w, GREETING_KEYWORDS, cutoff=0.80) for w in word_list):
            return "greeting", 0.80

        # ── Cancel check ────────────────────────────────
        if any(kw in text.lower() for kw in CANCEL_KEYWORDS):
            return "cancel", 0.90
        if any(fuzzy_match(w, CANCEL_KEYWORDS, cutoff=0.80) for w in word_list):
            return "cancel", 0.75

        # ── Info check ──────────────────────────────────
        if any(kw in text.lower() for kw in INFO_KEYWORDS):
            return "info", 0.88
        if any(fuzzy_match(w, INFO_KEYWORDS, cutoff=0.78) for w in word_list):
            return "info", 0.73

        # ── Booking check ───────────────────────────────
        if any(kw in text.lower() for kw in BOOKING_KEYWORDS):
            return "booking", 0.95
        if any(fuzzy_match(w, BOOKING_KEYWORDS, cutoff=0.78) for w in word_list):
            return "booking", 0.78

        return "fallback", 0.50


# ─────────────────────────────────────────────
# INSTANTIATE
# ─────────────────────────────────────────────
nlp = SimpleNLP()
ticket_db = []


# ─────────────────────────────────────────────
# CHAT ENDPOINT
# ─────────────────────────────────────────────
@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    user_input = req.message.strip()
    user_id = req.user_id

    if not user_input:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    try:
        # Detect language — fallback to English for very short/broken inputs
        try:
            lang = detect(user_input)
            if lang not in ["en", "ta", "hi", "te"]:
                lang = "en"
        except Exception:
            lang = "en"

        ticket_info = None

        # Detect intent (with fuzzy matching for poor English)
        detected_intent, confidence = nlp.detect_intent(user_input)

        # ── Build response ───────────────────────────────
        if detected_intent == "greeting":
            response_text = RESPONSES["greeting"].get(lang, RESPONSES["greeting"]["en"])

        elif detected_intent == "booking":
            count = nlp.extract_numbers(user_input, lang)
            date = nlp.extract_date(user_input)
            if date:
                ref = f"TKT-{uuid.uuid4().hex[:6].upper()}"
                ticket_info = {
                    "reference": ref,
                    "count": count,
                    "date": date,
                    "user_id": user_id,
                    "timestamp": datetime.now().isoformat()
                }
                ticket_db.append(ticket_info)
                template = RESPONSES["booking_success"].get(lang, RESPONSES["booking_success"]["en"])
                response_text = template.format(count=count, date=date, ref=ref)
                detected_intent = "booking"
                confidence = 1.0
            else:
                response_text = RESPONSES["missing_date"].get(lang, RESPONSES["missing_date"]["en"])
                detected_intent = "booking_incomplete"
                confidence = 0.8

        elif detected_intent == "info":
            # Fetch dynamic info from Django SaaS API
            try:
                import requests
                django_api = f"http://127.0.0.1:8000/api/museums/{req.museum_slug}/"
                response = requests.get(django_api, timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    response_text = (
                        f"ℹ️ {data['name']} Info:\n"
                        f"🕐 Timings: {data['timings']}\n"
                        f"💰 Entry: ₹{data['ticket_price_adult']} (Adults), ₹{data['ticket_price_child']} (Children)\n"
                        f"📍 Location: {data['location']}"
                    )
                else:
                    response_text = RESPONSES["info"].get(lang, RESPONSES["info"]["en"])
            except Exception as e:
                print(f"Error fetching museum config: {e}")
                response_text = RESPONSES["info"].get(lang, RESPONSES["info"]["en"])

        elif detected_intent == "cancel":
            response_text = RESPONSES["cancel"].get(lang, RESPONSES["cancel"]["en"])

        else:
            response_text = RESPONSES["fallback"].get(lang, RESPONSES["fallback"]["en"])

        return ChatResponse(
            response=response_text,
            intent=detected_intent,
            confidence=confidence,
            language=lang,
            ticket_info=ticket_info
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


# ─────────────────────────────────────────────
# OTHER ENDPOINTS
# ─────────────────────────────────────────────

@app.get("/tickets")
async def get_tickets():
    return {"tickets": ticket_db}

@app.get("/health")
async def health_check():
    return {"status": "ok", "timestamp": datetime.now().isoformat()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=9000, reload=True)