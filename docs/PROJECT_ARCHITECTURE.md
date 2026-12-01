# Project Architecture — AgriConnect AI

## System Overview

```text
React + Vite Frontend (Port 5173)
  ├── ThemeContext (Light/Dark CSS variables + localStorage)
  ├── LanguageContext (22 Scheduled Indian Languages + English)
  ├── AuthContext (JWT Bearer Token + Role Guards)
  ├── Axios REST Client (/api/*) + Socket.IO Client (Live Bid Rooms)
  └── Browser Web Speech API (Voice Input & Speech Synthesis)
          │
          ▼
Flask + Flask-SocketIO Backend (Port 5000)
  ├── Routes (Blueprints: auth, farmers, buyers, products, bidding,
  │           transactions, wallet, rewards, equipment, intelligence,
  │           assistant, admin)
  ├── Services
  │     ├── ai_agent.py (Optional Gemini + Local Rule-Based DB Engine)
  │     ├── market_analysis.py (MarketDataProvider abstraction)
  │     ├── demand_forecasting.py (OLS Linear Trend Forecaster)
  │     ├── recommendation.py (Market, Crop, Equipment Recommenders)
  │     └── reward_engine.py (Idempotent Loyalty Points Ledger)
  └── SQLAlchemy ORM -> SQLite (backend/instance/agriconnect.db)
```

## Key Design Decisions

- **Farmer-Controlled Bidding:** Highest bids are never automatically accepted; the farmer explicitly accepts or rejects bids. Accepting a bid atomically closes the listing, rejects competing bids, creates a `Transaction`, credits +100 loyalty points, and broadcasts Socket.IO updates.
- **Zero Mandatory External Credentials:** All AI, OTP, wallet, and market-intelligence modules run offline with transparent simulation labels.
- **Idempotency & Integrity:** Reward credits enforce a unique `(reward_account_id, action_key)` constraint; bids and wallet debits/top-ups support `idempotency_key` to prevent duplicate entries.
