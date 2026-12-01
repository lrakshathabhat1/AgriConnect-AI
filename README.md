# AgriConnect AI — An Intelligent Farmer-to-Market Direct Trading and Bidding Platform

**Tagline:** *"Empowering Farmers. Connecting Markets. Growing Futures."*

AgriConnect AI is a full-stack agricultural trading and stock-market-style live bidding prototype built to connect Indian farmers directly with verified wholesalers, retailers, agricultural companies, and consumers—removing unnecessary intermediaries while providing AI-assisted market intelligence, regional language accessibility, and farmer loyalty rewards.

---

## Problem Statement & Proposed Solution

Indian farmers frequently receive lower prices because they rely on commission agents and lack direct access to competitive buyers and market intelligence. AgriConnect AI addresses all nine proposed modules:

1. **Free Farmer Registration & Digital Profile:** 100% free farmer onboarding (no registration or subscription fee) with simulated demo OTP flow, state/district/village details, and language preference.
2. **Direct Farmer-to-Buyer Marketplace:** Crop listings with quantity, unit, quality grade, harvest date, minimum acceptable price, expected price, image upload, and multi-criteria search/filtering.
3. **Stock-Market-Style Live Bidding:** Real-time competitive bidding over Socket.IO (with automatic polling fallback). Farmers review competing offers and **always decide** which bid to accept—highest bids are never auto-accepted.
4. **AgriSathi AI Agricultural Assistant:** Conversational assistant grounded in live SQLite listings, bids, rewards, and sample market prices. Supports optional Google Gemini API via `GEMINI_API_KEY` and automatically falls back to a local rule-based + database engine.
5. **Multilingual & Voice Interface:** Language selector covering all **22 constitutionally scheduled Indian languages** plus English, with complete dictionaries for English, Hindi, and Kannada, structured dictionaries for the other 20 languages, and browser Speech Recognition / Speech Synthesis where supported.
6. **Farmer Rewards & Loyalty Credits:** Non-loan loyalty points automatically awarded on profile completion (+50), valid crop listing (+10), and accepted trades (+100), with duplicate-credit prevention.
7. **Agricultural Equipment Marketplace:** 7 equipment categories (Seeds, Fertilizers, Farming Tools, Irrigation, Sprayers, Tractors & Accessories, Harvesting Equipment) with sample sponsor offers, product comparison, cart, order tracking, and reward-point discount redemption.
8. **AI Market Intelligence Dashboard:** Recharts visualizations comparing crop prices, historical trends, demand index, market-wise tables, and local OLS linear-trend price forecasts.
9. **Buyer Prepaid Wallet (Sandbox):** Buyer-only simulated wallet with top-ups, ledger history, bid payment settlement, digital receipts, low-balance alerts, and simulated refunds.

---

## Technology Stack

- **Frontend:** React 18, Vite, JavaScript, HTML5, CSS3, React Router DOM, Lucide React, Recharts, Axios, Socket.IO Client
- **Backend:** Python 3, Flask, Flask-CORS, Flask-SocketIO (`threading` + `simple-websocket`), Flask-SQLAlchemy, Flask-JWT-Extended, Werkzeug, python-dotenv
- **Database:** SQLite (`backend/instance/agriconnect.db`) with automatic table creation and sample-data seeding

---

## Folder Structure

```text
Hackathon/
├── frontend/
│   ├── public/images/
│   └── src/
│       ├── components/
│       ├── context/
│       ├── pages/
│       ├── services/
│       ├── translations/
│       └── utils/
├── backend/
│   ├── app/
│   │   ├── models/
│   │   ├── routes/
│   │   ├── services/
│   │   └── utils/
│   ├── app.py
│   ├── requirements.txt
│   └── .env.example
├── database/
│   ├── schema.md
│   └── sample_data.md
├── docs/
│   ├── PROJECT_ARCHITECTURE.md
│   ├── API_DOCUMENTATION.md
│   └── TESTING_GUIDE.md
├── tests/
│   └── test_api.py
├── screenshots/
├── .gitignore
└── README.md
```

---

## Local Setup & Execution (Windows 11 / VS Code)

### Terminal 1 — Backend (Flask + Socket.IO on `http://127.0.0.1:5000`)

```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python app.py
```

### Terminal 2 — Frontend (React + Vite on `http://localhost:5173`)

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## Prototype Demo Login Credentials

> **Security Notice:** These credentials are seeded demonstration accounts for local hackathon evaluation only. Change or disable `AUTO_SEED_DEMO_DATA` before any public deployment.

| Role | Name | Mobile / Login | Password | Location |
|------|------|----------------|----------|----------|
| Farmer | Ravi Kumar | `9845011111` | `Farmer@123` | Shivamogga, Karnataka |
| Farmer | Lakshmi Devi | `9845022222` | `Farmer@123` | Mysuru, Karnataka |
| Farmer | Basavaraj Patil | `9845033333` | `Farmer@123` | Davanagere, Karnataka |
| Buyer | Arjun Mehta (Kaveri Fresh Mart) | `9880011111` | `Buyer@123` | Bengaluru, Karnataka |
| Buyer | Priya Nair (Deccan Agro Mills) | `9880022222` | `Buyer@123` | Hubballi, Karnataka |
| Buyer | Karthik Shetty (Sahyadri Retail) | `9880033333` | `Buyer@123` | Hassan, Karnataka |
| Admin | Platform Admin | `9900099000` | `Admin@123` | Platform Console |

---

## Testing

Run the automated backend API test suite from the project root:

```powershell
cd backend
.\venv\Scripts\python.exe -m pytest ..\tests\test_api.py -v
```

See [docs/TESTING_GUIDE.md](docs/TESTING_GUIDE.md), [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md), [docs/PROJECT_ARCHITECTURE.md](docs/PROJECT_ARCHITECTURE.md), and [database/schema.md](database/schema.md) for full details.

---

## Prototype Limitations & Attribution

- **Simulated Market Data:** Regional crop prices and demand trends in `market_price_history` are seeded demonstration datasets inspired by Karnataka APMC markets (Shivamogga, Bengaluru, Mysuru, Davanagere, Hassan, Hubballi, Belagavi). They are **not** live Agmarknet or `data.gov.in` / eNAM feeds.
- **Simulated Payments & OTP:** Buyer wallet top-ups, settlements, refunds, equipment checkouts, and registration OTPs are local sandbox simulations; no real UPI, bank, or SMS gateway is charged or invoked.
- **AI Engine:** Runs 100% locally using intent detection, SQLite queries, and OLS linear-trend forecasting unless an optional `GEMINI_API_KEY` is provided in `backend/.env`.
- **Multilingual Coverage:** Complete interface dictionaries are included for English, Hindi, and Kannada; all 22 constitutionally scheduled Indian languages are selectable with structured entries and English fallback.
- **Dataset/Resource Attribution:** Designed with architecture hooks for future integration with Agmarknet, `data.gov.in`, eNAM, AI4Bharat, and Bhashini resources.

## Screenshots

Place captured application screenshots inside `screenshots/` (for example: `landing.png`, `farmer-dashboard.png`, `live-bidding.png`, `market-intelligence.png`).

## Setup Instructions

### Prerequisites
Make sure the following software is installed:
- Python 3.x
- Node.js and npm
- Git
- Visual Studio Code (recommended)

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AgriConnect-AI
```

Replace the URL with the actual GitHub repository URL.

### 2. Backend Setup

Open a terminal in the project directory:

```powershell
cd backend
python -m venv venv
```

Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Environment Configuration

Create the required `.env` file using the environment variables expected by the application.

Configure the database and JWT secret key as required.

Do not share private API keys or passwords.

### 4. Start the Backend

```bash
python app.py
```

Backend URL:

`http://127.0.0.1:5000`

### 5. Frontend Setup

Open a second terminal:

```bash
cd frontend
npm install
```

### 6. Start the Frontend

```bash
npm run dev
```

Frontend URL:

`http://localhost:5173`

Open the frontend URL in your browser to access AgriConnect AI.

**Note:** Keep both frontend and backend servers running while using the application.
