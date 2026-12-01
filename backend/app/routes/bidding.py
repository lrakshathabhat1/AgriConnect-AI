import uuid
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import IntegrityError
from app.extensions import db, socketio
from app.models.product import ProductListing
from app.models.bid import Bid
from app.models.transaction import Transaction
from app.models.user import Notification, User
from app.services.reward_engine import award_points, get_reward_rules
from app.utils.decorators import role_required, get_current_user
from app.utils.validators import parse_positive_float

bidding_bp = Blueprint("bidding", __name__)


def _emit_safe(event_name: str, payload: dict, room: str = None):
    try:
        if room:
            socketio.emit(event_name, payload, to=room)
        else:
            socketio.emit(event_name, payload)
    except Exception:
        pass


@bidding_bp.route("/listing/<int:listing_id>", methods=["GET"])
def get_listing_bids(listing_id):
    listing = db.session.get(ProductListing, listing_id)
    if not listing:
        return jsonify({"error": "Listing not found."}), 404

    bids = (
        Bid.query.filter_by(listing_id=listing_id)
        .order_by(Bid.amount.desc(), Bid.created_at.desc())
        .all()
    )
    return jsonify(
        {
            "listing": listing.to_dict(),
            "bids": [b.to_dict() for b in bids],
        }
    )


@bidding_bp.route("/place", methods=["POST"])
@role_required("buyer")
def place_bid():
    user = get_current_user()
    data = request.get_json(silent=True) or {}
    listing_id = data.get("listing_id")
    idempotency_key = (data.get("idempotency_key") or "").strip() or None
    delivery_notes = (data.get("delivery_notes") or "Standard APMC / Farm-gate pickup").strip()

    if not listing_id:
        return jsonify({"error": "listing_id is required."}), 400

    if idempotency_key:
        existing = Bid.query.filter_by(idempotency_key=idempotency_key).first()
        if existing:
            return jsonify({"message": "Bid already recorded.", "bid": existing.to_dict()}), 200

    listing = db.session.get(ProductListing, listing_id)
    if not listing:
        return jsonify({"error": "Crop listing not found."}), 404

    if listing.farmer_id == user.id:
        return jsonify({"error": "You cannot place a bid on your own listing."}), 403

    if listing.status != "open":
        return jsonify({"error": "Bidding is closed for this listing."}), 400

    try:
        amount = parse_positive_float(data.get("amount"), "Bid amount")
        quantity = parse_positive_float(data.get("quantity") or listing.quantity, "Quantity")
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    if quantity > listing.quantity:
        return jsonify({"error": f"Bid quantity cannot exceed available {listing.quantity} {listing.unit}."}), 400

    if amount < listing.min_price:
        return (
            jsonify(
                {
                    "error": f"Bid amount must be at least the minimum acceptable price of ₹{listing.min_price}/{listing.unit}."
                }
            ),
            400,
        )

    if listing.current_highest_bid > 0 and amount <= listing.current_highest_bid:
        return (
            jsonify(
                {
                    "error": f"Your bid must beat the current highest bid of ₹{listing.current_highest_bid}/{listing.unit}."
                }
            ),
            400,
        )

    # Mark previous active bids as outbid and collect notified buyer IDs
    previous_active_bids = Bid.query.filter_by(listing_id=listing.id, status="active").all()
    outbid_buyer_ids = set()
    for prev in previous_active_bids:
        prev.status = "outbid"
        if prev.buyer_id != user.id:
            outbid_buyer_ids.add(prev.buyer_id)

    new_bid = Bid(
        listing_id=listing.id,
        buyer_id=user.id,
        amount=amount,
        quantity=quantity,
        delivery_notes=delivery_notes,
        status="active",
        idempotency_key=idempotency_key,
    )
    db.session.add(new_bid)

    listing.current_highest_bid = amount
    listing.bid_count = (listing.bid_count or 0) + 1

    buyer_label = (
        user.buyer_profile.business_name if user.buyer_profile else user.name
    )

    # Notify farmer
    farmer_notif = Notification(
        user_id=listing.farmer_id,
        title=f"New Bid on {listing.crop_name}",
        message=f"{buyer_label} placed ₹{amount:,.2f}/{listing.unit} for {quantity} {listing.unit}.",
        category="bid",
        reference_id=listing.id,
    )
    db.session.add(farmer_notif)

    # Notify outbid buyers
    for ob_id in outbid_buyer_ids:
        db.session.add(
            Notification(
                user_id=ob_id,
                title=f"Outbid Alert: {listing.crop_name}",
                message=f"A higher bid of ₹{amount:,.2f}/{listing.unit} was placed on {listing.crop_name} (#{listing.id}).",
                category="outbid",
                reference_id=listing.id,
            )
        )

    db.session.commit()

    bid_payload = new_bid.to_dict()
    listing_payload = listing.to_dict()
    _emit_safe(
        "bid_placed",
        {"listing": listing_payload, "bid": bid_payload},
        room=f"listing_{listing.id}",
    )
    _emit_safe(
        "marketplace_bid_update",
        {"listing_id": listing.id, "current_highest_bid": listing.current_highest_bid, "bid_count": listing.bid_count},
    )
    _emit_safe("notification", farmer_notif.to_dict(), room=f"user_{listing.farmer_id}")
    for ob_id in outbid_buyer_ids:
        _emit_safe(
            "notification",
            {"title": f"Outbid Alert: {listing.crop_name}", "listing_id": listing.id},
            room=f"user_{ob_id}",
        )

    return (
        jsonify(
            {
                "message": "Competitive bid placed successfully.",
                "bid": bid_payload,
                "listing": listing_payload,
            }
        ),
        201,
    )


@bidding_bp.route("/<int:bid_id>/accept", methods=["POST"])
@role_required("farmer")
def accept_bid(bid_id):
    user = get_current_user()
    bid = db.session.get(Bid, bid_id)
    if not bid:
        return jsonify({"error": "Bid not found."}), 404

    listing = db.session.get(ProductListing, bid.listing_id)
    if not listing:
        return jsonify({"error": "Associated listing not found."}), 404

    if listing.farmer_id != user.id:
        return jsonify({"error": "Only the listing owner can accept a bid."}), 403

    if listing.status != "open" or listing.accepted_bid_id is not None:
        return jsonify({"error": "This listing is already closed or already has an accepted bid."}), 409

    if bid.status not in {"active", "outbid"}:
        return jsonify({"error": f"Bid is not eligible for acceptance (status: {bid.status})."}), 400

    buyer_user = db.session.get(User, bid.buyer_id)
    if not buyer_user or not buyer_user.is_active or buyer_user.role != "buyer":
        return jsonify({"error": "Buyer account is invalid or inactive."}), 400

    if bid.quantity <= 0 or bid.quantity > listing.quantity or bid.amount < listing.min_price:
        return jsonify({"error": "Bid quantity or price failed validation against the listing."}), 400

    # Prevent duplicate transaction creation
    existing_txn = Transaction.query.filter_by(listing_id=listing.id).first()
    if existing_txn:
        return jsonify({"error": "A transaction already exists for this listing."}), 409

    try:
        # Accept chosen bid and reject others atomically
        bid.status = "accepted"
        other_bids = Bid.query.filter(Bid.listing_id == listing.id, Bid.id != bid.id).all()
        rejected_buyers = set()
        for other in other_bids:
            if other.status in {"active", "outbid"}:
                other.status = "rejected"
                if other.buyer_id != bid.buyer_id:
                    rejected_buyers.add(other.buyer_id)

        listing.status = "closed"
        listing.accepted_bid_id = bid.id
        if bid.amount > listing.current_highest_bid:
            listing.current_highest_bid = bid.amount

        total_amount = round(bid.amount * bid.quantity, 2)
        ref_code = f"TXN-{uuid.uuid4().hex[:8].upper()}"

        txn = Transaction(
            reference_code=ref_code,
            listing_id=listing.id,
            bid_id=bid.id,
            farmer_id=listing.farmer_id,
            buyer_id=bid.buyer_id,
            crop_name=listing.crop_name,
            quantity=bid.quantity,
            unit=listing.unit,
            agreed_price_per_unit=bid.amount,
            total_amount=total_amount,
            payment_status="pending",
            transaction_status="pending_payment",
            payment_method="demo_wallet",
            receipt_notes="Bid accepted by farmer. Ready for buyer demo wallet settlement.",
        )
        db.session.add(txn)
        db.session.flush()

        # Award farmer loyalty points (+100 for successful accepted trade)
        rules = get_reward_rules()
        award_points(
            user.id,
            rules.get("completed_transaction", 100),
            f"Accepted winning bid for {listing.crop_name} ({ref_code})",
            action_key=f"txn_{txn.id}",
            notify=True,
        )

        # Notify winning buyer & rejected buyers
        db.session.add(
            Notification(
                user_id=bid.buyer_id,
                title=f"Bid Accepted: {listing.crop_name}",
                message=f"Farmer {user.name} accepted your bid of ₹{bid.amount:,.2f}/{listing.unit}. Reference: {ref_code}. Complete payment in Wallet/Transactions.",
                category="accepted",
                reference_id=txn.id,
            )
        )
        for rb_id in rejected_buyers:
            db.session.add(
                Notification(
                    user_id=rb_id,
                    title=f"Listing Closed: {listing.crop_name}",
                    message=f"Farmer {user.name} accepted another bid for {listing.crop_name} (#{listing.id}).",
                    category="rejected",
                    reference_id=listing.id,
                )
            )

        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Concurrent acceptance detected. Transaction already recorded."}), 409

    _emit_safe(
        "bid_accepted",
        {
            "listing": listing.to_dict(),
            "accepted_bid": bid.to_dict(),
            "transaction": txn.to_dict(),
        },
        room=f"listing_{listing.id}",
    )
    _emit_safe(
        "notification",
        {"title": f"Bid Accepted: {listing.crop_name}", "reference_code": ref_code},
        room=f"user_{bid.buyer_id}",
    )

    return jsonify(
        {
            "message": "Bid accepted! Listing closed, transaction recorded, and reward points credited.",
            "listing": listing.to_dict(),
            "bid": bid.to_dict(),
            "transaction": txn.to_dict(),
        }
    )


@bidding_bp.route("/<int:bid_id>/reject", methods=["POST"])
@role_required("farmer")
def reject_bid(bid_id):
    user = get_current_user()
    bid = db.session.get(Bid, bid_id)
    if not bid:
        return jsonify({"error": "Bid not found."}), 404

    listing = db.session.get(ProductListing, bid.listing_id)
    if not listing or listing.farmer_id != user.id:
        return jsonify({"error": "Only the listing owner can reject a bid."}), 403

    if listing.status != "open":
        return jsonify({"error": "Cannot reject bids on a closed listing."}), 400
    if bid.status == "accepted":
        return jsonify({"error": "Cannot reject an already accepted bid."}), 400

    bid.status = "rejected"

    # Recompute current highest remaining active/outbid bid
    remaining = (
        Bid.query.filter(
            Bid.listing_id == listing.id,
            Bid.status.in_(["active", "outbid"]),
        )
        .order_by(Bid.amount.desc())
        .all()
    )
    if remaining:
        remaining[0].status = "active"
        for r in remaining[1:]:
            r.status = "outbid"
        listing.current_highest_bid = remaining[0].amount
    else:
        listing.current_highest_bid = 0.0

    db.session.add(
        Notification(
            user_id=bid.buyer_id,
            title=f"Bid Rejected: {listing.crop_name}",
            message=f"Farmer {user.name} rejected your bid of ₹{bid.amount:,.2f}/{listing.unit} on {listing.crop_name}.",
            category="rejected",
            reference_id=listing.id,
        )
    )
    db.session.commit()

    _emit_safe(
        "bid_rejected",
        {"listing": listing.to_dict(), "rejected_bid_id": bid.id},
        room=f"listing_{listing.id}",
    )

    return jsonify({"message": "Bid rejected.", "bid": bid.to_dict(), "listing": listing.to_dict()})
