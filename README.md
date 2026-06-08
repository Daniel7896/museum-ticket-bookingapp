# Museum SaaS Platform 🏛️🎟️

An enterprise-grade, Multi-Tenant Micro SaaS platform designed to modernize ticketing for small to medium-sized museums, art galleries, and pop-up exhibitions.

This repository features a highly scalable architecture consisting of a **Django Backend**, a **FastAPI NLP Chatbot**, and a cross-platform **Flutter Frontend**, all backed by a globally scalable **Supabase (PostgreSQL)** database.

---

## 🌟 Key Features

*   **Multi-Tenant Architecture ("Zero-Leakage"):** Securely host multiple independent museums on a single database instance. Data queries are strictly bound to individual tenants via foreign keys.
*   **Conversational AI Ticket Booking:** End customers bypass clunky checkout pages and instead chat with a multilingual AI (English, Hindi, Tamil, Telugu) to book tickets natively via natural language.
*   **Self-Serve B2B Onboarding:** Museum owners can independently sign up, creating isolated database partitions and admin accounts automatically.
*   **Stripe Subscription Billing:** Built-in monetization pipeline with Stripe Checkout and Webhooks. Museum owners get a free trial and are seamlessly upsold to a premium monthly subscription.
*   **Cross-Platform Client:** A beautiful, responsive Flutter application that works seamlessly on iOS, Android, and Web browsers.

---

## 🛠️ Tech Stack

### 1. The Core API (Django REST Framework)
*   **Role:** Handles database transactions, SaaS tenant boundaries, user authentication (JWT), Stripe webhooks, and the B2B admin dashboard.
*   **Database:** Supabase (PostgreSQL).

### 2. The NLP Engine (FastAPI)
*   **Role:** An independent microservice that processes raw text using `langdetect` and regex-based Natural Language Processing to extract ticket booking intent, quantities, and dates.
*   **Why a Microservice?** Heavy text-processing tasks run independently, ensuring the main Django transactional database is never blocked.

### 3. The End-User Client (Flutter)
*   **Role:** The customer-facing application. Connects dynamically to the Django API to load the specific museum's branding and sends chat messages to the FastAPI backend via a Django proxy.

---

## 🚀 Quick Start Guide

### Prerequisites
*   Python 3.10+
*   Flutter SDK 3.x
*   Supabase Account (Free tier is fine)
*   Stripe Account (For billing)

### 1. Backend Setup (Django)
```bash
cd backend_django
python -m venv venv
source venv/Scripts/activate  # (or venv\Scripts\activate on Windows)
pip install -r requirements.txt
```
*Copy `.env.example` to `.env` and fill in your Supabase and Stripe keys.*
```bash
python manage.py migrate
python manage.py runserver 8000
```

### 2. AI Chatbot Setup (FastAPI)
```bash
cd fastapi_chatbot
python -m venv venv2
source venv2/Scripts/activate
pip install -r requirements.txt
python -m uvicorn main:app --host 127.0.0.1 --port 9000 --reload
```

### 3. Frontend Setup (Flutter)
```bash
cd frontend_flutter
flutter pub get
flutter run -d chrome  # (or select your mobile emulator)
```

---

## 📖 Further Reading
If you are evaluating this project for acquisition, please refer to:
*   [ACQUISITION.md](./ACQUISITION.md) for the Business Blueprint & Monetization Strategy.
*   [ARCHITECTURE.md](./ARCHITECTURE.md) for a deep dive into the security and multi-tenant design.
