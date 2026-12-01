from flask import Blueprint, jsonify
from app.models.bid import Bid
from app.models.transaction import Transaction
from app.models.wallet import Wallet
from app.models.user import Notification
from app.services.recommendation import recommend_crops_for_buyer
from app.utils.decorators import role_required, get_current_user
from app.extensions import db

buyers_bp = Blueprint("buyers", __name__)


@buyers_bp.route("/dashboard", methods=["GET"])
@role_required("buyer")
def buyer_dashboard():
    user = get_current_user()
    wallet = user.wallet
    if not wallet:
        wallet = Wallet(user_id=user.id, balance=0.0, currency="INR")
        db.session.add(wallet)
        db.session.commit()

    bids = (
        Bid.query.filter_by(buyer_id=user.id)
        .order_by(Bid.created_at.desc())
        .all()
    )
    active_bids = [b for b in bids if b.status in {"active", "outbid"}]
    accepted_bids = [b for b in bids if b.status == "accepted"]

    transactions = (
        Transaction.query.filter_by(buyer_id=user.id)
        .order_by(Transaction.created_at.desc())
        .all()
    )

    district = user.buyer_profile.district if user.buyer_profile else None
    recommended_crops = recommend_crops_for_buyer(buyer_district=district, limit=4)

    notifications = (
        Notification.query.filter_by(user_id=user.id)
        .order_by(Notification.created_at.desc())
        .limit(8)
        .all()
    )

    return jsonify(
        {
            "buyer": user.to_dict(),
            "stats": {
                "wallet_balance": round(wallet.balance, 2),
                "active_bids_count": len(active_bids),
                "accepted_bids_count": len(accepted_bids),
                "purchase_count": len(transactions),
                "low_balance_warning": wallet.balance < 5000.0,
            },
            "bids": [b.to_dict() for b in bids[:15]],
            "transactions": [t.to_dict() for t in transactions[:10]],
            "recommended_crops": recommended_crops,
            "notifications": [n.to_dict() for n in notifications],
        }
    )


@buyers_bp.route("/bids", methods=["GET"])
@role_required("buyer")
def buyer_bids():
    user = get_current_user()
    bids = (
        Bid.query.filter_by(buyer_id=user.id)
        .order_by(Bid.created_at.desc())
        .all()
    )
    return jsonify({"bids": [b.to_dict() for b in bids]})
