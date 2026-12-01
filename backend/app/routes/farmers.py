from flask import Blueprint, jsonify
from app.models.product import ProductListing
from app.models.bid import Bid
from app.models.transaction import Transaction
from app.models.user import Notification
from app.services.reward_engine import get_or_create_reward_account
from app.services.market_analysis import MarketDataProvider
from app.utils.decorators import role_required, get_current_user
from app.extensions import db

farmers_bp = Blueprint("farmers", __name__)


@farmers_bp.route("/dashboard", methods=["GET"])
@role_required("farmer")
def farmer_dashboard():
    user = get_current_user()
    listings = (
        ProductListing.query.filter_by(farmer_id=user.id)
        .order_by(ProductListing.created_at.desc())
        .all()
    )
    listing_ids = [l.id for l in listings]

    active_listings = sum(1 for l in listings if l.status == "open")
    total_bids_received = sum(l.bid_count for l in listings)
    highest_current_bid = max(
        (l.current_highest_bid for l in listings if l.status == "open"), default=0.0
    )

    transactions = (
        Transaction.query.filter_by(farmer_id=user.id)
        .order_by(Transaction.created_at.desc())
        .all()
    )

    recent_bids = []
    if listing_ids:
        recent_bids = (
            Bid.query.filter(Bid.listing_id.in_(listing_ids))
            .order_by(Bid.created_at.desc())
            .limit(15)
            .all()
        )

    reward_account = get_or_create_reward_account(user.id)
    db.session.commit()

    notifications = (
        Notification.query.filter_by(user_id=user.id)
        .order_by(Notification.created_at.desc())
        .limit(8)
        .all()
    )

    market_highlights = MarketDataProvider.get_crop_comparison()[:6]

    return jsonify(
        {
            "farmer": user.to_dict(),
            "stats": {
                "active_listings": active_listings,
                "total_listings": len(listings),
                "total_bids_received": total_bids_received,
                "highest_current_bid": highest_current_bid,
                "completed_transactions": len(transactions),
                "available_reward_points": reward_account.available_points,
            },
            "listings": [l.to_dict() for l in listings],
            "recent_bids": [b.to_dict() for b in recent_bids],
            "recent_transactions": [t.to_dict() for t in transactions[:5]],
            "notifications": [n.to_dict() for n in notifications],
            "market_highlights": market_highlights,
        }
    )


@farmers_bp.route("/listings", methods=["GET"])
@role_required("farmer")
def farmer_listings():
    user = get_current_user()
    listings = (
        ProductListing.query.filter_by(farmer_id=user.id)
        .order_by(ProductListing.created_at.desc())
        .all()
    )
    return jsonify({"listings": [l.to_dict(include_bids=True) for l in listings]})
