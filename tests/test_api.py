import io
import os
import sys
import pytest
from openpyxl import load_workbook

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app import create_app


@pytest.fixture()
def app_and_client(tmp_path):
    db_file = tmp_path / "test_agriconnect.db"
    cfg = {
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{db_file}",
        "AUTO_SEED_DEMO_DATA": True,
        "GEMINI_API_KEY": "",
    }
    app = create_app(cfg)
    with app.test_client() as test_client:
        yield app, test_client, cfg


@pytest.fixture()
def client(app_and_client):
    return app_and_client[1]


def _auth(token):
    return {"Authorization": f"Bearer {token}"}


def test_health_and_seeded_marketplace(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.get_json()["status"] == "ok"

    prod_res = client.get("/api/products?status=open")
    assert prod_res.status_code == 200
    assert len(prod_res.get_json()["listings"]) >= 10


def test_complete_transaction_workflow_reports_and_persistence(tmp_path):
    db_file = tmp_path / "persist_test.db"
    cfg = {
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{db_file}",
        "AUTO_SEED_DEMO_DATA": True,
        "GEMINI_API_KEY": "",
    }
    app1 = create_app(cfg)
    client = app1.test_client()

    # 1. Farmer registration (+50 pts) & login
    f_reg = client.post(
        "/api/auth/register",
        json={
            "role": "farmer",
            "name": "Suresh Gowda",
            "mobile": "9845098765",
            "password": "Password123",
            "state": "Karnataka",
            "district": "Shivamogga",
            "village": "Sagara",
            "main_crops": "Tomato, Rice",
            "preferred_language": "kn",
        },
    )
    assert f_reg.status_code == 201
    f_login = client.post("/api/auth/login", json={"identifier": "9845098765", "password": "Password123"})
    assert f_login.status_code == 200
    farmer_token = f_login.get_json()["access_token"]

    # Empty transaction report check before any trade
    empty_pdf = client.get("/api/transactions/report/pdf?preset=all", headers=_auth(farmer_token))
    assert empty_pdf.status_code == 404
    assert "No transactions" in empty_pdf.get_json()["error"]

    # 2. Crop listing creation (+10 pts)
    list_res = client.post(
        "/api/products",
        json={
            "crop_name": "Tomato",
            "category": "Vegetables",
            "quantity": 20,
            "unit": "quintal",
            "quality_grade": "Grade A+",
            "harvest_date": "2026-12-01",
            "min_price": 2000,
            "expected_price": 2400,
            "state": "Karnataka",
            "district": "Shivamogga",
        },
        headers=_auth(farmer_token),
    )
    assert list_res.status_code == 201
    listing_id = list_res.get_json()["listing"]["id"]

    # 3. Buyer registration & login + Wallet top-up
    b1_reg = client.post(
        "/api/auth/register",
        json={
            "role": "buyer",
            "name": "Rohan Traders",
            "business_name": "Rohan Agro Mart",
            "mobile": "9880098765",
            "email": "rohan@example.com",
            "password": "Password123",
            "buyer_type": "Wholesaler",
            "location": "Bengaluru, Karnataka",
        },
    )
    assert b1_reg.status_code == 201
    b1_token = client.post(
        "/api/auth/login", json={"identifier": "9880098765", "password": "Password123"}
    ).get_json()["access_token"]

    topup = client.post(
        "/api/wallet/add-funds",
        json={"amount": 80000, "payment_method": "Simulated UPI Sandbox"},
        headers=_auth(b1_token),
    )
    assert topup.status_code == 201
    assert topup.get_json()["wallet"]["balance"] == 80000.0

    b2_token = client.post(
        "/api/auth/login", json={"identifier": "9880022222", "password": "Buyer@123"}
    ).get_json()["access_token"]

    # 4. Rejection of below-minimum bid & competing bids
    bad_bid = client.post(
        "/api/bidding/place",
        json={"listing_id": listing_id, "amount": 1500, "quantity": 20},
        headers=_auth(b1_token),
    )
    assert bad_bid.status_code == 400

    bid1 = client.post(
        "/api/bidding/place",
        json={"listing_id": listing_id, "amount": 2100, "quantity": 20},
        headers=_auth(b1_token),
    )
    assert bid1.status_code == 201

    bid2 = client.post(
        "/api/bidding/place",
        json={"listing_id": listing_id, "amount": 2300, "quantity": 20},
        headers=_auth(b2_token),
    )
    assert bid2.status_code == 201
    bid2_id = bid2.get_json()["bid"]["id"]

    # Buyer cannot accept bid
    assert client.post(f"/api/bidding/{bid2_id}/accept", headers=_auth(b2_token)).status_code == 403

    # 5. Farmer accepts bid -> closes listing, creates transaction, awards +100 pts
    accept_res = client.post(f"/api/bidding/{bid2_id}/accept", headers=_auth(farmer_token))
    assert accept_res.status_code == 200
    txn = accept_res.get_json()["transaction"]
    txn_id = txn["id"]
    assert txn["total_amount"] == 46000.0
    assert accept_res.get_json()["listing"]["status"] == "closed"

    # Duplicate acceptance blocked
    dup_accept = client.post(f"/api/bidding/{bid2_id}/accept", headers=_auth(farmer_token))
    assert dup_accept.status_code == 409

    # Further bids on closed listing rejected
    closed_bid = client.post(
        "/api/bidding/place",
        json={"listing_id": listing_id, "amount": 2500, "quantity": 20},
        headers=_auth(b1_token),
    )
    assert closed_bid.status_code == 400

    # Reward points check: 50 + 10 + 100 = 160
    rw = client.get("/api/rewards", headers=_auth(farmer_token)).get_json()
    assert rw["account"]["available_points"] == 160

    # 6. Farmer & Buyer transaction history
    f_txns = client.get("/api/transactions", headers=_auth(farmer_token)).get_json()
    b2_txns = client.get("/api/transactions", headers=_auth(b2_token)).get_json()
    assert len(f_txns["transactions"]) == 1
    assert any(t["id"] == txn_id for t in b2_txns["transactions"])
    # Buyer 1 who lost the bid must NOT see Buyer 2's transaction
    b1_txns = client.get("/api/transactions", headers=_auth(b1_token)).get_json()
    assert all(t["id"] != txn_id for t in b1_txns["transactions"])

    # 7. Wallet settlement + duplicate payment prevention
    pay1 = client.post(f"/api/transactions/{txn_id}/pay", headers=_auth(b2_token))
    assert pay1.status_code == 200
    assert pay1.get_json()["transaction"]["payment_status"] == "paid"
    balance_after_pay = pay1.get_json()["wallet"]["balance"]

    pay2 = client.post(f"/api/transactions/{txn_id}/pay", headers=_auth(b2_token))
    assert pay2.status_code == 200
    w_after = client.get("/api/wallet", headers=_auth(b2_token)).get_json()["wallet"]["balance"]
    assert w_after == balance_after_pay  # never double-deducted

    # 8. PDF & Excel Reports + Role-based access + Date validation
    pdf_res = client.get("/api/transactions/report/pdf?preset=today", headers=_auth(farmer_token))
    assert pdf_res.status_code == 200
    assert pdf_res.data.startswith(b"%PDF")

    xlsx_res = client.get("/api/transactions/report/excel?preset=7d", headers=_auth(b2_token))
    assert xlsx_res.status_code == 200
    wb = load_workbook(io.BytesIO(xlsx_res.data))
    assert "Transactions" in wb.sheetnames
    assert "Summary" in wb.sheetnames
    assert wb["Transactions"].max_row >= 5

    # Invalid custom date range
    bad_range = client.get(
        "/api/transactions/report/pdf?preset=custom&start_date=2026-12-10&end_date=2026-12-01",
        headers=_auth(farmer_token),
    )
    assert bad_range.status_code == 400

    # Admin platform-wide report
    adm_token = client.post(
        "/api/auth/login", json={"identifier": "9900099000", "password": "Admin@123"}
    ).get_json()["access_token"]
    adm_pdf = client.get("/api/transactions/report/pdf?preset=all", headers=_auth(adm_token))
    assert adm_pdf.status_code == 200

    # 9. Simulate Backend Restart -> verify SQLite persistence
    app2 = create_app(cfg)
    client2 = app2.test_client()
    f_login2 = client2.post("/api/auth/login", json={"identifier": "9845098765", "password": "Password123"})
    assert f_login2.status_code == 200
    tok2 = f_login2.get_json()["access_token"]
    persisted_txns = client2.get("/api/transactions", headers=_auth(tok2)).get_json()["transactions"]
    assert len(persisted_txns) == 1
    assert persisted_txns[0]["payment_status"] == "paid"
    assert persisted_txns[0]["total_amount"] == 46000.0


def test_equipment_reward_redemption_and_admin_rbac(client):
    f_login = client.post("/api/auth/login", json={"identifier": "9845011111", "password": "Farmer@123"})
    f_token = f_login.get_json()["access_token"]

    assert client.get("/api/admin/overview", headers=_auth(f_token)).status_code == 403

    eq_list = client.get("/api/equipment").get_json()["equipment"]
    first_eq = eq_list[0]
    order_res = client.post(
        "/api/equipment/orders",
        json={
            "items": [{"equipment_id": first_eq["id"], "qty": 1}],
            "reward_points_used": 50,
            "shipping_address": "Tirthahalli, Shivamogga",
        },
        headers=_auth(f_token),
    )
    assert order_res.status_code == 201
    assert order_res.get_json()["order"]["reward_points_used"] == 50


def test_agrisathi_ai_20_multilingual_and_db_questions(client):
    # Log in as Demo Farmer Ravi (has listings, bids, reward points, transaction)
    f_token = client.post(
        "/api/auth/login", json={"identifier": "9845011111", "password": "Farmer@123"}
    ).get_json()["access_token"]
    b_token = client.post(
        "/api/auth/login", json={"identifier": "9880011111", "password": "Buyer@123"}
    ).get_json()["access_token"]

    cases = [
        # (query, language, token, expected_intent, must_contain_any)
        ("What is the current market price of tomatoes?", "en", f_token, "crop_price", ["Tomato"]),
        ("Which market offers a better price for rice?", "en", f_token, "market_comparison", ["Rice", "APMC"]),
        ("Should I sell my onions now?", "en", f_token, "selling_recommendation", ["Onion"]),
        ("What is the price of arecanut?", "en", f_token, "crop_price", ["Arecanut", "do not currently have"]),
        ("What is the price of coconut?", "en", f_token, "crop_price", ["Coconut", "do not currently have"]),
        ("How many reward points do I have?", "en", f_token, "reward_points", ["190"]),
        ("What is the highest bid for my crop?", "en", f_token, "highest_bid", ["2,320", "2320.0", "Kaveri"]),
        ("Show my crop listings", "en", f_token, "farmer_listings", ["Tomato", "Rice"]),
        ("Show my recent transactions", "en", f_token, "transaction_history", ["TXN-DEMO-0001"]),
        ("What is my wallet balance?", "en", b_token, "buyer_wallet", ["125,000"]),
        ("Tell me about equipment discounts", "en", f_token, "equipment_discounts", ["Equipment"]),
        ("How do I list my produce?", "en", f_token, "listing_instructions", ["Create Listing"]),
        ("Tips for grain moisture and storage", "en", f_token, "general_agriculture", ["moisture"]),
        # Kannada questions (including user's exact examples!)
        ("ಈಗ ಸದ್ಯದಲ್ಲಿ ಯಾವ ಬೆಳೆಗೆ ಉತ್ತಮ ವ್ಯಾಪಾರ ಮಾಡುವ?", "kn", f_token, "selling_recommendation", ["ಬೇಡಿಕೆ", "ಮಾದರಿ"]),
        ("ಈಗಿನ ಸಮಯದಲ್ಲಿ ಅಡಿಕೆಯ ಬೆಳೆಯನ್ನು ತಿಳಿಸಿ.", "kn", f_token, "crop_price", ["ಅಡಿಕೆ", "ಲಭ್ಯವಿಲ್ಲ"]),
        ("ಟೊಮ್ಯಾಟೊ ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಎಷ್ಟು?", "kn", f_token, "crop_price", ["ಟೊಮ್ಯಾಟೊ"]),
        ("ನನ್ನ ಬೆಳೆಗಳಿಗೆ ಎಷ್ಟು ಬಿಡ್ ಬಂದಿದೆ?", "kn", f_token, "live_bids", ["ಬಿಡ್"]),
        ("ನನ್ನ ರಿವಾರ್ಡ್ ಪಾಯಿಂಟ್ಸ್ ಎಷ್ಟು?", "kn", f_token, "reward_points", ["190"]),
        ("ಯಾವ ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಉತ್ತಮ ಬೆಲೆ ಸಿಗುತ್ತದೆ?", "kn", f_token, "market_comparison", ["ಮಾರುಕಟ್ಟೆ"]),
        # Hindi question
        ("मेरे पास कितने रिवॉर्ड अंक हैं?", "hi", f_token, "reward_points", ["190"]),
        # Unclear query -> clarification, NOT welcome greeting
        ("asdfghjkl xyz 123", "en", f_token, "unclear", ["couldn't match"]),
    ]

    replies = []
    for query, lang, tok, exp_intent, expected_tokens in cases:
        res = client.post(
            "/api/assistant/ask",
            json={"query": query, "language": lang},
            headers=_auth(tok),
        )
        assert res.status_code == 200
        body = res.get_json()
        assert body["mode"] == "local_rule_based"
        assert body["intent"] == exp_intent, f"Query '{query}' got intent {body['intent']} instead of {exp_intent}"
        assert any(t in body["reply"] for t in expected_tokens), f"Query '{query}' reply missing {expected_tokens}: {body['reply']}"
        assert "Welcome to AgriSathi AI" not in body["reply"]
        replies.append(body["reply"])

    # Ensure different questions produce diverse answers (not stuck on one static reply)
    assert len(set(replies)) >= 18
