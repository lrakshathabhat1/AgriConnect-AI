import uuid
from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models.wallet import Wallet, WalletTransaction
from app.models.user import Notification
from app.utils.decorators import role_required, get_current_user
from app.utils.validators import parse_positive_float

wallet_bp = Blueprint("wallet", __name__)


@wallet_bp.route("", methods=["GET"])
@role_required("buyer")
def get_wallet():
    user = get_current_user()
    wallet = user.wallet
    if not wallet:
        wallet = Wallet(user_id=user.id, balance=0.0, currency="INR")
        db.session.add(wallet)
        db.session.commit()

    txns = (
        WalletTransaction.query.filter_by(wallet_id=wallet.id)
        .order_by(WalletTransaction.created_at.desc())
        .all()
    )
    return jsonify(
        {
            "wallet": wallet.to_dict(),
            "low_balance": wallet.balance < 5000.0,
            "transactions": [t.to_dict() for t in txns],
            "disclaimer": "Simulated sandbox prepaid wallet for hackathon demonstration only. No real bank/UPI charges occur.",
        }
    )


@wallet_bp.route("/add-funds", methods=["POST"])
@role_required("buyer")
def add_funds():
    user = get_current_user()
    data = request.get_json(silent=True) or {}
    idempotency_key = (data.get("idempotency_key") or "").strip() or None
    payment_method = (data.get("payment_method") or "Simulated UPI Sandbox").strip()

    try:
        amount = parse_positive_float(data.get("amount"), "Top-up amount")
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    if amount < 100 or amount > 500000:
        return jsonify({"error": "Demo top-up amount must be between ₹100 and ₹5,00,000."}), 400

    if idempotency_key:
        existing = WalletTransaction.query.filter_by(idempotency_key=idempotency_key).first()
        if existing:
            return jsonify({"message": "Top-up already processed.", "wallet": user.wallet.to_dict(), "transaction": existing.to_dict()}), 200

    wallet = user.wallet
    if not wallet:
        wallet = Wallet(user_id=user.id, balance=0.0, currency="INR")
        db.session.add(wallet)
        db.session.flush()

    wallet.balance = round(wallet.balance + amount, 2)
    ref_code = f"WLT-{uuid.uuid4().hex[:8].upper()}"
    wt = WalletTransaction(
        wallet_id=wallet.id,
        tx_type="credit",
        amount=amount,
        balance_after=wallet.balance,
        description=f"Simulated Sandbox Top-up via {payment_method}",
        payment_method=payment_method,
        reference_code=ref_code,
        idempotency_key=idempotency_key,
        status="completed",
    )
    db.session.add(wt)
    db.session.add(
        Notification(
            user_id=user.id,
            title="Demo Wallet Funded",
            message=f"Added ₹{amount:,.2f} (sandbox) to your buyer wallet. New balance: ₹{wallet.balance:,.2f}.",
            category="wallet",
        )
    )
    db.session.commit()

    return (
        jsonify(
            {
                "message": f"₹{amount:,.2f} added to demo wallet.",
                "wallet": wallet.to_dict(),
                "transaction": wt.to_dict(),
            }
        ),
        201,
    )
