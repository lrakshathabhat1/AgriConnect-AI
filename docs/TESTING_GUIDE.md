# AgriConnect AI — Testing & Verification Guide

## Automated Backend API Tests

Run the pytest suite covering registration, login, listing creation, competitive bidding, bid acceptance, transaction payment, reward updates, wallet credits/debits, admin authorization, and AI fallback:

```powershell
cd backend
.\venv\Scripts\python.exe -m pytest ..\tests\test_api.py -v
```

## Frontend Production Build Verification

```powershell
cd frontend
npm run build
```

## Manual End-to-End Walkthrough

1. Register a new Farmer for free at `/register` (verify +50 loyalty points credited).
2. Create a new crop listing at `/farmer/create-listing` (verify +10 points credited).
3. Open an incognito window or log in as Demo Buyer (`9880011111` / `Buyer@123`).
4. Top up Buyer Wallet (`/wallet`) and place a bid on the farmer's listing (`/bidding/<id>`).
5. Log in as a second buyer (`9880022222` / `Buyer@123`) and place a higher bid (verify first buyer receives an outbid alert).
6. Return to Farmer account, accept the highest bid, verify listing closes, transaction is created, and +100 reward points are credited.
7. Settle the transaction from the Buyer account (`Transactions -> Pay via Wallet`) and inspect the digital receipt.
8. Verify Dark/Light theme persistence across page reload and test AgriSathi AI + Language Selector.
