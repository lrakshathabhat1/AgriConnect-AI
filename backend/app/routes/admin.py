import json
from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import User, ProductListing, Bid, Transaction, Equipment
from app.utils.decorators import role_required, get_current_user
from app.utils.validators import parse_positive_float

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/overview", methods=["GET"])
@role_required("admin")
def admin_overview():
    total_farmers = User.query.filter_by(role="farmer").count()
    total_buyers = User.query.filter_by(role="buyer").count()
    active_listings = ProductListing.query.filter_by(status="open").count()
    total_listings = ProductListing.query.count()
    total_bids = Bid.query.count()
    completed_transactions = Transaction.query.count()
    total_trade_value = (
        db.session.query(db.func.coalesce(db.func.sum(Transaction.total_amount), 0.0)).scalar()
        or 0.0
    )

    recent_listings = (
        ProductListing.query.order_by(ProductListing.created_at.desc()).limit(10).all()
    )
    recent_bids = Bid.query.order_by(Bid.created_at.desc()).limit(10).all()
    recent_transactions = (
        Transaction.query.order_by(Transaction.created_at.desc()).limit(10).all()
    )

    return jsonify(
        {
            "stats": {
                "total_farmers": total_farmers,
                "total_buyers": total_buyers,
                "active_listings": active_listings,
                "total_listings": total_listings,
                "total_bids": total_bids,
                "completed_transactions": completed_transactions,
                "total_trade_value": round(float(total_trade_value), 2),
            },
            "recent_listings": [l.to_dict() for l in recent_listings],
            "recent_bids": [b.to_dict() for b in recent_bids],
            "recent_transactions": [t.to_dict() for t in recent_transactions],
        }
    )


@admin_bp.route("/users", methods=["GET"])
@role_required("admin")
def list_users():
    role_filter = (request.args.get("role") or "").strip().lower()
    query = User.query
    if role_filter and role_filter != "all":
        query = query.filter_by(role=role_filter)
    users = query.order_by(User.created_at.desc()).all()
    return jsonify({"users": [u.to_dict() for u in users]})


@admin_bp.route("/users/<int:user_id>/toggle", methods=["PATCH"])
@role_required("admin")
def toggle_user_status(user_id):
    current = get_current_user()
    if current.id == user_id:
        return jsonify({"error": "You cannot deactivate your own admin account."}), 400

    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "User not found."}), 404

    user.is_active = not user.is_active
    db.session.commit()
    return jsonify(
        {
            "message": f"User {user.name} is now {'active' if user.is_active else 'inactive'}.",
            "user": user.to_dict(),
        }
    )


@admin_bp.route("/listings", methods=["GET"])
@role_required("admin")
def admin_listings():
    listings = ProductListing.query.order_by(ProductListing.created_at.desc()).all()
    return jsonify({"listings": [l.to_dict() for l in listings]})


@admin_bp.route("/bids", methods=["GET"])
@role_required("admin")
def admin_bids():
    bids = Bid.query.order_by(Bid.created_at.desc()).all()
    return jsonify({"bids": [b.to_dict() for b in bids]})


@admin_bp.route("/transactions", methods=["GET"])
@role_required("admin")
def admin_transactions():
    txns = Transaction.query.order_by(Transaction.created_at.desc()).all()
    return jsonify({"transactions": [t.to_dict() for t in txns]})


@admin_bp.route("/equipment", methods=["GET"])
@role_required("admin")
def admin_equipment_list():
    items = Equipment.query.order_by(Equipment.id.desc()).all()
    return jsonify({"equipment": [e.to_dict() for e in items]})


@admin_bp.route("/equipment", methods=["POST"])
@role_required("admin")
def admin_create_equipment():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    category = (data.get("category") or "Farming Tools").strip()
    if not name:
        return jsonify({"error": "Equipment name is required."}), 400
    try:
        price = parse_positive_float(data.get("price"), "Price")
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    eq = Equipment(
        name=name,
        category=category,
        price=price,
        discount_percent=float(data.get("discount_percent") or 0.0),
        sponsor_label=(data.get("sponsor_label") or "Sample Partner Offer (Demo)").strip(),
        company_offer_text=(data.get("company_offer_text") or "Farmer Direct Offer").strip(),
        image_url=(data.get("image_url") or "/images/eq-tools.svg").strip(),
        description=(data.get("description") or "").strip(),
        specifications_json=json.dumps(data.get("specifications") or {}),
        stock=int(data.get("stock") or 20),
        reward_eligible=bool(data.get("reward_eligible", True)),
        max_reward_discount_points=int(data.get("max_reward_discount_points") or 200),
        is_active=True,
    )
    db.session.add(eq)
    db.session.commit()
    return jsonify({"message": "Equipment item added.", "equipment": eq.to_dict()}), 201


@admin_bp.route("/equipment/<int:eq_id>", methods=["PUT"])
@role_required("admin")
def admin_update_equipment(eq_id):
    eq = db.session.get(Equipment, eq_id)
    if not eq:
        return jsonify({"error": "Equipment not found."}), 404

    data = request.get_json(silent=True) or {}
    for field in ["name", "category", "sponsor_label", "company_offer_text", "description"]:
        if field in data:
            setattr(eq, field, str(data[field]).strip())
    if "price" in data:
        eq.price = float(data["price"])
    if "discount_percent" in data:
        eq.discount_percent = float(data["discount_percent"])
    if "stock" in data:
        eq.stock = int(data["stock"])
    if "is_active" in data:
        eq.is_active = bool(data["is_active"])

    db.session.commit()
    return jsonify({"message": "Equipment updated.", "equipment": eq.to_dict()})
