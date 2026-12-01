# AgriConnect AI — REST & WebSocket API Documentation

Base URL: `http://127.0.0.1:5000/api`  
Authentication: `Authorization: Bearer <JWT_ACCESS_TOKEN>`

## Authentication (`/api/auth`)

- `POST /api/auth/register` — Register `farmer` (free) or `buyer`. Returns `{ access_token, user }`.
- `POST /api/auth/login` — Login with `{ identifier, password }`. Returns `{ access_token, user }`.
- `POST /api/auth/demo-otp` — Generates simulated prototype OTP (`123456`) for mobile validation demos.
- `GET /api/auth/me` — Returns current user, unread notifications, reward points / wallet balance.
- `PUT /api/auth/profile` — Update user profile & preferred language.
- `GET /api/auth/notifications`, `POST /api/auth/notifications/<id>/read`, `POST /api/auth/notifications/read-all`.

## Marketplace & Products (`/api/products`)

- `GET /api/products` — Filter by `search`, `category`, `location`, `quality`, `status`, `min_price`, `max_price`, `sort`.
- `GET /api/products/<id>` — Listing details, farmer info, and bid history.
- `POST /api/products` (Farmer JWT) — Create crop listing (JSON or `multipart/form-data` with `image`). Credits +10 reward points.
- `PUT /api/products/<id>` (Farmer owner or Admin) — Update or close listing.

## Live Bidding (`/api/bidding`)

- `GET /api/bidding/listing/<listing_id>` — Listing summary + ordered bids.
- `POST /api/bidding/place` (Buyer JWT) — Body: `{ listing_id, amount, quantity, delivery_notes, idempotency_key }`. Validates `amount >= min_price` and `amount > current_highest_bid`. Emits Socket.IO `bid_placed`.
- `POST /api/bidding/<bid_id>/accept` (Farmer owner JWT) — Closes listing, marks bid `accepted`, creates `Transaction`, awards +100 reward points, emits `bid_accepted`.
- `POST /api/bidding/<bid_id>/reject` (Farmer owner JWT) — Rejects bid and recomputes active highest bid.

## Transactions & Buyer Prepaid Wallet (`/api/transactions`, `/api/wallet`)

- `GET /api/transactions` — Role-scoped trade records.
- `POST /api/transactions/<id>/pay` (Buyer JWT) — Atomic debit from buyer demo wallet; marks transaction `paid`/`completed`.
- `POST /api/transactions/<id>/refund` (Buyer/Admin JWT) — Simulated refund back to buyer wallet.
- `GET /api/wallet` (Buyer JWT) — Wallet balance and ledger.
- `POST /api/wallet/add-funds` (Buyer JWT) — Simulated top-up (`100` to `500000` INR).

## Rewards & Equipment (`/api/rewards`, `/api/equipment`)

- `GET /api/rewards` (Farmer/Admin JWT) — Loyalty points balance, rules, and ledger.
- `GET /api/equipment` — Filter agricultural equipment by `search`, `category`, `reward_eligible`.
- `GET /api/equipment/orders`, `POST /api/equipment/orders` — Checkout equipment cart with optional farmer reward points redemption.

## AI & Market Intelligence (`/api/intelligence`, `/api/assistant`)

- `GET /api/intelligence/overview` — Sample crop comparisons, platform highlights, and forecasts.
- `GET /api/intelligence/crop/<crop_name>` — Historical series, mandi table, recommendation, and OLS forecast.
- `POST /api/assistant/ask` — Query AgriSathi AI with optional JWT context and `language`.

## Admin (`/api/admin`) — Admin JWT Only

- `GET /api/admin/overview`, `GET /api/admin/users`, `PATCH /api/admin/users/<id>/toggle`
- `GET /api/admin/listings`, `GET /api/admin/bids`, `GET /api/admin/transactions`
- `GET/POST /api/admin/equipment`, `PUT /api/admin/equipment/<id>`

## Socket.IO Events

- Client emits: `join_listing { listing_id }`, `leave_listing { listing_id }`, `join_user { user_id }`
- Server emits: `bid_placed`, `bid_accepted`, `bid_rejected`, `marketplace_bid_update`, `notification`
