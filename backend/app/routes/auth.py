from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import create_access_token, jwt_required
from app.extensions import db
from app.models.user import User, FarmerProfile, BuyerProfile, Notification
from app.models.wallet import Wallet
from app.services.reward_engine import award_points, get_or_create_reward_account, get_reward_rules
from app.utils.decorators import get_current_user
from app.utils.validators import validate_mobile, normalize_mobile, validate_email

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/demo-otp", methods=["POST"])
def send_demo_otp():
    """
    Simulated OTP generator for prototype demonstration.
    Structured so a real SMS/OTP provider (e.g. MSG91/Twilio) can replace this later.
    """
    data = request.get_json(silent=True) or {}
    mobile = data.get("mobile", "")
    if not validate_mobile(mobile):
        return jsonify({"error": "Please enter a valid 10-digit Indian mobile number."}), 400

    return jsonify(
        {
            "message": "Simulated demo OTP generated (no real SMS sent).",
            "demo_otp": "123456",
            "is_simulated": True,
        }
    )


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    role = (data.get("role") or "").strip().lower()
    if role not in {"farmer", "buyer"}:
        return jsonify({"error": "Role must be either 'farmer' or 'buyer'."}), 400

    name = (data.get("name") or "").strip()
    mobile_raw = (data.get("mobile") or "").strip()
    email_raw = (data.get("email") or "").strip().lower()
    email = email_raw or None
    password = data.get("password") or ""
    preferred_language = (data.get("preferred_language") or "en").strip()

    if len(name) < 2:
        return jsonify({"error": "Full name must be at least 2 characters."}), 400
    if not validate_mobile(mobile_raw):
        return jsonify({"error": "Please provide a valid 10-digit Indian mobile number."}), 400
    mobile = normalize_mobile(mobile_raw)

    if email and not validate_email(email):
        return jsonify({"error": "Please provide a valid email address."}), 400
    if role == "buyer" and not email:
        return jsonify({"error": "Email address is required for buyer registration."}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters long."}), 400

    # Validate role-specific required fields before creating the User row
    if role == "farmer":
        state = (data.get("state") or "Karnataka").strip()
        district = (data.get("district") or "").strip()
        village = (data.get("village") or "").strip()
        main_crops = (data.get("main_crops") or "").strip()
        farmer_type = (data.get("farmer_type") or "Smallholder").strip()
        if not district:
            return jsonify({"error": "District is required for farmer registration."}), 400
    else:
        business_name = (data.get("business_name") or "").strip()
        buyer_type = (data.get("buyer_type") or "Wholesaler").strip()
        location = (data.get("location") or "").strip()
        if not business_name or not location:
            return jsonify({"error": "Business name and location are required for buyer registration."}), 400

    if User.query.filter_by(mobile=mobile).first():
        return jsonify({"error": "An account with this mobile number already exists."}), 409
    if email and User.query.filter(User.email.ilike(email)).first():
        return jsonify({"error": "An account with this email already exists."}), 409

    user = User(
        name=name,
        mobile=mobile,
        email=email,
        role=role,
        preferred_language=preferred_language,
        is_active=True,
        is_demo=False,
    )
    user.set_password(password)
    db.session.add(user)
    db.session.flush()

    if role == "farmer":
        profile = FarmerProfile(
            user_id=user.id,
            state=state,
            district=district,
            village=village,
            main_crops=main_crops,
            farmer_type=farmer_type,
            profile_completed=True,
        )
        db.session.add(profile)
        db.session.flush()

        # Free farmer registration + profile completion loyalty reward
        rules = get_reward_rules()
        award_points(
            user.id,
            rules.get("profile_complete", 50),
            "Free farmer registration & profile completion bonus",
            action_key="profile_complete",
            notify=True,
        )
        db.session.add(
            Notification(
                user_id=user.id,
                title="Welcome to AgriConnect AI",
                message="Your farmer account is active (100% Free). Start listing produce to receive live buyer bids!",
                category="system",
            )
        )
    else:
        parts = [p.strip() for p in location.split(",")]
        district = parts[0] if parts else location
        state = parts[1] if len(parts) > 1 else "Karnataka"

        profile = BuyerProfile(
            user_id=user.id,
            business_name=business_name,
            buyer_type=buyer_type,
            location=location,
            district=district,
            state=state,
            verified=True,
        )
        db.session.add(profile)
        # Optional prepaid wallet initialized at 0 INR (no upfront charge)
        db.session.add(Wallet(user_id=user.id, balance=0.0, currency="INR"))
        db.session.add(
            Notification(
                user_id=user.id,
                title="Buyer Account Ready",
                message="Welcome to AgriConnect AI. Browse live crop lots and place competitive bids anytime.",
                category="system",
            )
        )

    db.session.commit()
    token = create_access_token(identity=str(user.id))
    return (
        jsonify(
            {
                "message": "Registration successful.",
                "access_token": token,
                "user": user.to_dict(),
            }
        ),
        201,
    )


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    identifier = (data.get("identifier") or data.get("mobile") or data.get("email") or "").strip()
    password = data.get("password") or ""

    if not identifier or not password:
        return jsonify({"error": "Mobile/Email and password are required."}), 400

    normalized = normalize_mobile(identifier) if validate_mobile(identifier) else identifier.lower()
    user = User.query.filter(
        (User.mobile == normalized) | (User.email.ilike(normalized))
    ).first()

    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid credentials. Please check your mobile/email and password."}), 401

    if not user.is_active:
        return jsonify({"error": "This account has been deactivated by an administrator."}), 403

    token = create_access_token(identity=str(user.id))
    return jsonify(
        {
            "message": "Login successful.",
            "access_token": token,
            "user": user.to_dict(),
        }
    )


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    user = get_current_user()
    if not user:
        return jsonify({"error": "User not found."}), 404

    unread_count = Notification.query.filter_by(user_id=user.id, is_read=False).count()
    payload = user.to_dict()
    payload["unread_notifications"] = unread_count
    if user.role == "farmer":
        acct = get_or_create_reward_account(user.id)
        db.session.commit()
        payload["reward_points"] = acct.available_points
    elif user.role == "buyer" and user.wallet:
        payload["wallet_balance"] = round(user.wallet.balance, 2)

    return jsonify({"user": payload})


@auth_bp.route("/profile", methods=["PUT"])
@jwt_required()
def update_profile():
    user = get_current_user()
    if not user:
        return jsonify({"error": "User not found."}), 404

    data = request.get_json(silent=True) or {}
    if "name" in data and len(data["name"].strip()) >= 2:
        user.name = data["name"].strip()
    if "preferred_language" in data and data["preferred_language"].strip():
        user.preferred_language = data["preferred_language"].strip()

    if user.role == "farmer" and user.farmer_profile:
        fp = user.farmer_profile
        for field in ["state", "district", "village", "main_crops", "farmer_type"]:
            if field in data and data[field] is not None:
                setattr(fp, field, str(data[field]).strip())
        if "farm_size_acres" in data:
            try:
                fp.farm_size_acres = max(0.1, float(data["farm_size_acres"]))
            except (TypeError, ValueError):
                pass
    elif user.role == "buyer" and user.buyer_profile:
        bp = user.buyer_profile
        for field in ["business_name", "buyer_type", "location", "state", "district"]:
            if field in data and data[field] is not None:
                setattr(bp, field, str(data[field]).strip())

    db.session.commit()
    return jsonify({"message": "Profile updated successfully.", "user": user.to_dict()})


@auth_bp.route("/notifications", methods=["GET"])
@jwt_required()
def get_notifications():
    user = get_current_user()
    if not user:
        return jsonify({"error": "User not found."}), 404

    items = (
        Notification.query.filter_by(user_id=user.id)
        .order_by(Notification.created_at.desc())
        .limit(40)
        .all()
    )
    unread_count = Notification.query.filter_by(user_id=user.id, is_read=False).count()
    return jsonify(
        {
            "notifications": [n.to_dict() for n in items],
            "unread_count": unread_count,
        }
    )


@auth_bp.route("/notifications/<int:notif_id>/read", methods=["POST"])
@jwt_required()
def mark_notification_read(notif_id):
    user = get_current_user()
    notif = Notification.query.filter_by(id=notif_id, user_id=user.id).first()
    if not notif:
        return jsonify({"error": "Notification not found."}), 404
    notif.is_read = True
    db.session.commit()
    return jsonify({"message": "Marked as read."})


@auth_bp.route("/notifications/read-all", methods=["POST"])
@jwt_required()
def mark_all_notifications_read():
    user = get_current_user()
    Notification.query.filter_by(user_id=user.id, is_read=False).update({"is_read": True})
    db.session.commit()
    return jsonify({"message": "All notifications marked as read."})
