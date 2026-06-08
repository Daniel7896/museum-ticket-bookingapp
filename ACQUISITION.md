# Acquisition Blueprint: Museum SaaS 📈

This document outlines the business model, target market, and growth potential of the Museum SaaS platform for potential acquirers.

## The Problem
Small to medium-sized museums, local art galleries, and pop-up exhibitions often rely on outdated ticketing methods:
1. Selling physical paper tickets at a counter.
2. Using generalized event platforms (like Eventbrite) that take massive cuts (up to 10% + $1.50 per ticket).
3. Maintaining slow, confusing custom websites that frustrate mobile users.

## The Solution
A dedicated "B2B2C" platform that gives museum owners a digital, self-serve dashboard, while giving end-customers a lightning-fast conversational AI interface to book tickets directly on their mobile devices.

---

## 💰 The Business Model (B2B SaaS)

The platform is engineered to generate highly predictable MRR (Monthly Recurring Revenue) through a standard SaaS subscription model.

### The Stripe Billing Pipeline
The codebase currently implements a **Free Trial to Paid** pipeline integrated tightly with Stripe:
1. **Frictionless Onboarding:** Museum owners sign up via `/signup`. No credit card is required upfront. The system instantly provisions their secure database partition and Admin Dashboard.
2. **The Hook:** The owner experiences the value of the platform immediately.
3. **The Upsell:** The dashboard displays an "Upgrade to Pro" warning banner. 
4. **The Conversion:** Clicking upgrade routes the owner to a secure Stripe Checkout Session.
5. **Automated Fulfillment:** A built-in Stripe Webhook (`/billing/webhook/`) automatically catches the successful payment event and flips the museum's database `subscription_status` to `active`.

*Suggested Pricing Tier: $49/month or $499/year per museum.*

---

## 🎯 Target Audience (The Go-To-Market Strategy)

### 1. Independent Museums & Heritage Sites
These organizations often operate on tight budgets and rely on volunteers. A $49/month system that automates ticketing and answers basic tourist questions via AI (e.g., "What time do you open?") saves them hundreds of hours in phone calls.

### 2. Pop-Up Art Installations
"Instagrammable" pop-up museums usually exist for 3 to 6 months. They do not want to sign 2-year contracts with legacy ticketing providers. A self-serve, month-to-month SaaS product is the perfect fit.

---

## 🚀 Growth & Expansion Opportunities

If you acquire this codebase, here are the highest ROI features you can build next to increase the valuation:

1. **Transaction Fee Model (Alternative Revenue):** Instead of a $49 monthly fee, modify the Stripe integration to take a $0.50 cut of *every ticket sold*. For high-volume museums, this drastically increases your revenue.
2. **QR Code Scanning App:** Build a simple scanner feature into the Flutter app so museum staff can scan tickets at the door to prevent duplicates.
3. **Custom Domains:** Allow museums to point their own URL (e.g., `tickets.thelouvre.com`) to your hosted Flutter instance for a true white-label experience.
