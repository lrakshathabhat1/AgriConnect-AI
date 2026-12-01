# AgriConnect AI — Database Schema

SQLite database managed via Flask-SQLAlchemy (`backend/app/models/`). Tables are automatically created and seeded on startup.

## Entity Overview

1. **`users`** (`id`, `name`, `mobile` [unique], `email` [unique nullable], `password_hash`, `role` [`farmer|buyer|admin`], `preferred_language`, `is_active`, `is_demo`, `created_at`, `updated_at`)
2. **`farmer_profiles`** (`id`, `user_id` [FK -> `users.id` unique], `state`, `district`, `village`, `main_crops`, `farmer_type`, `farm_size_acres`, `profile_completed`, `created_at`)
3. **`buyer_profiles`** (`id`, `user_id` [FK -> `users.id` unique], `business_name`, `buyer_type`, `location`, `state`, `district`, `verified`, `created_at`)
4. **`product_listings`** (`id`, `farmer_id` [FK -> `users.id`], `crop_name`, `category`, `image_url`, `quantity`, `unit`, `quality_grade`, `harvest_date`, `min_price`, `expected_price`, `current_highest_bid`, `bid_count`, `state`, `district`, `delivery_info`, `description`, `status` [`open|closed|cancelled`], `accepted_bid_id`, `created_at`, `updated_at`)
5. **`bids`** (`id`, `listing_id` [FK -> `product_listings.id`], `buyer_id` [FK -> `users.id`], `amount`, `quantity`, `delivery_notes`, `status` [`active|outbid|accepted|rejected`], `idempotency_key` [unique], `created_at`, `updated_at`)
6. **`transactions`** (`id`, `reference_code` [unique], `listing_id` [FK], `bid_id` [FK unique], `farmer_id` [FK], `buyer_id` [FK], `crop_name`, `quantity`, `unit`, `agreed_price_per_unit`, `total_amount`, `payment_status` [`pending|paid|refunded`], `transaction_status`, `payment_method`, `receipt_notes`, `created_at`, `paid_at`)
7. **`wallets`** (`id`, `user_id` [FK unique], `balance`, `currency`, `updated_at`)
8. **`wallet_transactions`** (`id`, `wallet_id` [FK], `tx_type` [`credit|debit|refund`], `amount`, `balance_after`, `description`, `payment_method`, `reference_code` [unique], `idempotency_key` [unique], `status`, `created_at`)
9. **`reward_accounts`** (`id`, `user_id` [FK unique], `available_points`, `total_earned`, `total_redeemed`, `updated_at`)
10. **`reward_transactions`** (`id`, `reward_account_id` [FK], `tx_type` [`earn|redeem`], `points`, `reason`, `action_key` [unique per account], `created_at`)
11. **`equipment`** (`id`, `name`, `category`, `price`, `discount_percent`, `sponsor_label`, `company_offer_text`, `image_url`, `description`, `specifications_json`, `stock`, `reward_eligible`, `max_reward_discount_points`, `is_active`, `created_at`)
12. **`equipment_orders`** (`id`, `order_code` [unique], `user_id` [FK], `total_mrp`, `sponsor_discount`, `reward_points_used`, `reward_discount_amount`, `final_amount`, `payment_method`, `status`, `shipping_address`, `items_json`, `created_at`)
13. **`market_price_history`** (`id`, `crop_name`, `market_name`, `state`, `district`, `modal_price`, `min_price`, `max_price`, `unit`, `demand_index`, `recorded_date`, `is_simulated`)
14. **`notifications`** (`id`, `user_id` [FK], `title`, `message`, `category`, `reference_id`, `is_read`, `created_at`)
