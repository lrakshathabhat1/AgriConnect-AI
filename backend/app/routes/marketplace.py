import json
import uuid
from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models.equipment import Equipment, EquipmentOrder
from app.models.user import Notification
from app.services.reward_engine import redeem_points, get_or_create_reward_account, get_reward_rules
from app.services.recommendation import recommend_equipment_for_farmer
from app.utils.decorators import role_required, get_current_user

marketplace_bp = Blueprint("equipment_marketplace", __name__)


@marketplace_bp.route("", methods=["GET"])
def list_equipment():
    search = (request.args.get("search") or "").strip()
    category = (request.args.get("category") or "").strip()
    reward_only = request.args.get("reward_eligible", "").lower() == "true"

    query = Equipment.query.filter_by(is_active=True)
    if search:
        like = f"%{search}%"
        query = query.filter(
            (Equipment.name.ilike(like)) | (Equipment.description.ilike(like))
        )
    if category and category.lower() != "all":
        query = query.filter(Equipment.category.ilike(category))
    if reward_only:
        query = query.filter(Equipment.reward_eligible.is_(True))

    items = query.order_by(Equipment.id.asc()).all()
    return jsonify({"equipment": [e.to_dict() for e in items]})


@marketplace_bp.route("/recommended", methods=["GET"])
@role_required("farmer")
def recommended_equipment():
    user = get_current_user()
    main_crops = user.farmer_profile.main_crops if user.farmer_profile else ""
    acct = get_or_create_reward_account(user.id)
    db.session.commit()
    recs = recommend_equipment_for_farmer(main_crops, acct.available_points)
    return jsonify({"recommended": recs, "available_points": acct.available_points})


@marketplace_bp.route("/orders", methods=["GET"])
@role_required("farmer", "buyer", "admin")
def list_orders():
    user = get_current_user()
    if user.role == "admin":
        orders = EquipmentOrder.query.order_by(EquipmentOrder.created_at.desc()).all()
    else:
        orders = (
            EquipmentOrder.query.filter_by(user_id=user.id)
            .order_by(EquipmentOrder.created_at.desc())
            .all()
        )
    return jsonify({"orders": [o.to_dict() for o in orders]})


@marketplace_bp.route("/orders", methods=["POST"])
@role_required("farmer", "buyer")
def place_equipment_order():
    user = get_current_user()
    data = request.get_json(silent=True) or {}
    cart_items = data.get("items") or []
    shipping_address = (data.get("shipping_address") or "").strip()
    points_to_redeem = int(data.get("reward_points_used") or 0)

    if not cart_items:
        return jsonify({"error": "Cart cannot be empty."}), 400
    if not shipping_address:
        if user.role == "farmer" and user.farmer_profile:
            fp = user.farmer_profile
            shipping_address = f"{fp.village}, {fp.district}, {fp.state}".strip(", ")
        elif user.role == "buyer" and user.buyer_profile:
            shipping_address = user.buyer_profile.location
        else:
            return jsonify({"error": "Shipping address is required."}), 400

    total_mrp = 0.0
    total_after_sponsor = 0.0
    max_redeemable_points = 0
    order_lines = []

    for line in cart_items:
        eq_id = line.get("equipment_id")
        qty = int(line.get("qty") or 1)
        if qty <= 0:
            return jsonify({"error": "Item quantity must be at least 1."}), 400
        eq = Equipment.query.filter_by(id=eq_id, is_active=True).first()
        if not eq:
            return jsonify({"error": f"Equipment item #{eq_id} not found."}), 404
        if eq.stock < qty:
            return jsonify({"error": f"Insufficient stock for {eq.name}."}), 400

        line_mrp = round(eq.price * qty, 2)
        unit_discounted = eq.discounted_price()
        line_discounted = round(unit_discounted * qty, 2)

        total_mrp += line_mrp
        total_after_sponsor += line_discounted
        if eq.reward_eligible:
            max_redeemable_points += eq.max_reward_discount_points * qty

        eq.stock -= qty
        order_lines.append(
            {
                "equipment_id": eq.id,
                "name": eq.name,
                "qty": qty,
                "mrp": eq.price,
                "unit_price": unit_discounted,
                "line_total": line_discounted,
            }
        )

    sponsor_discount = round(total_mrp - total_after_sponsor, 2)
    reward_discount_amount = 0.0
    used_points = 0

    if points_to_redeem > 0:
        if user.role != "farmer":
            return jsonify({"error": "Only farmers can redeem farmer loyalty points."}), 403
        if points_to_redeem > max_redeemable_points:
            return (
                jsonify(
                    {
                        "error": f"Requested points exceed item cap ({max_redeemable_points} pts max for this cart)."
                    }
                ),
                400,
            )
        rules = get_reward_rules()
        point_val = float(rules.get("point_value_inr", 1.0))
        max_cash_off = min(total_after_sponsor, points_to_redeem * point_val)
        used_points = int(max_cash_off / point_val)
        reward_discount_amount = round(used_points * point_val, 2)

    final_amount = round(max(0.0, total_after_sponsor - reward_discount_amount), 2)
    order_code = f"EQP-{uuid.uuid4().hex[:7].upper()}"

    if used_points > 0:
        try:
            redeem_points(
                user.id,
                used_points,
                f"Equipment order {order_code} discount",
                action_key=f"redeem_{order_code}",
            )
        except ValueError as exc:
            db.session.rollback()
            return jsonify({"error": str(exc)}), 400

    order = EquipmentOrder(
        order_code=order_code,
        user_id=user.id,
        total_mrp=round(total_mrp, 2),
        sponsor_discount=sponsor_discount,
        reward_points_used=used_points,
        reward_discount_amount=reward_discount_amount,
        final_amount=final_amount,
        payment_method="Simulated Demo Checkout",
        status="confirmed",
        shipping_address=shipping_address,
        items_json=json.dumps(order_lines),
    )
    db.session.add(order)
    db.session.add(
        Notification(
            user_id=user.id,
            title="Equipment Order Confirmed",
            message=f"Order {order_code} confirmed for ₹{final_amount:,.2f} (Simulated Demo Checkout).",
            category="order",
        )
    )
    db.session.commit()

    return (
        jsonify(
            {
                "message": "Equipment order placed successfully (simulated checkout).",
                "order": order.to_dict(),
            }
        ),
        201,
    )
