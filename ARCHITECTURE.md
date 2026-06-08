# Technical Architecture 🏗️

This document explains the structural design of the Museum SaaS platform, detailing how data is kept secure and how the system remains performant under load.

## The Microservices Approach

The platform is split into two distinct backend services. 

### Service 1: The Transactional Core (Django)
*   **Responsibility:** Database management, B2B user authentication, Stripe webhooks, and the Museum Admin Dashboard.
*   **Why Django?** Django provides an incredibly robust ORM (Object-Relational Mapper) which is perfect for building the strict security rules required for a Multi-Tenant SaaS.

### Service 2: The NLP Engine (FastAPI)
*   **Responsibility:** Processing raw user chat strings into actionable intents (e.g., extracting "I want 2 tickets for tomorrow" into JSON).
*   **Why FastAPI?** Natural Language Processing (NLP) is computationally expensive. If the NLP engine was built inside Django, a spike in users chatting with the bot could block database threads and prevent people from actually paying for tickets. By isolating the Chatbot in a lightning-fast asynchronous FastAPI microservice, the core database remains incredibly stable.

---

## Zero-Leakage Multi-Tenancy

The most critical aspect of any SaaS is preventing **Data Leakage** (Museum A accidentally seeing Museum B's revenue).

### The Security Mechanism
1.  **The `MuseumTenant` Model:** Every museum that signs up creates a unique record in the `core_museumtenant` table.
2.  **Strict Foreign Keys:** Every single ticket (`Booking`) sold is permanently bound to a `MuseumTenant` ID via a Foreign Key.
3.  **The Entry Point Guard:** When a museum owner logs into their Django Dashboard, the system queries their `UserProfile` to determine their assigned museum. The query for bookings is strictly hardcoded to `Booking.objects.filter(museum=request.user.profile.museum)`.
4.  **Fail-Secure:** If a user somehow manages to bypass the UI without an assigned museum, the query defaults to returning 0 records rather than returning the entire global database.

---

## The Conversational AI Flow

1.  **The Trigger:** A customer types "What time do you open?" into the Flutter mobile app.
2.  **The Context:** The Flutter app attaches the specific museum's ID (e.g., `museum_slug: "the-louvre"`) to the JSON payload.
3.  **The Proxy:** The payload hits the Django API (`/api/chatbot/`), which verifies the request and forwards it to the internal FastAPI service.
4.  **The Intelligence:** FastAPI uses `langdetect` to identify the language (English, Hindi, Tamil, Telugu) and regex mapping to identify the intent (`info`).
5.  **The Dynamic Retrieval:** Recognizing the user wants information, FastAPI fires a quick REST call back to Django's config endpoint (`/api/museums/the-louvre/`) to retrieve the live, up-to-date timings and prices for that specific museum.
6.  **The Delivery:** FastAPI formats the database response into conversational text in the user's native language and sends it back to the Flutter app.

---

## Infrastructure

*   **Database:** Supabase (PostgreSQL). Transitioned from SQLite to Supabase to support production-grade connection pooling (pgbouncer), which is essential when the FastAPI microservice and Django monolith are hitting the database simultaneously.
