import os
import uuid
from flask import Blueprint, request, jsonify, current_app
from app.extensions import db
from app.models.product import ProductListing
from app.services.reward_engine import award_points, get_reward_rules
from app.utils.decorators import role_required, get_current_user
from app.utils.validators import parse_positive_float, allowed_file, safe_filename

products_bp = Blueprint("products", __name__)

DEFAULT_CROP_IMAGES = {
    "tomato": "/images/crop-tomato.svg",
    "rice": "/images/crop-rice.svg",
    "onion": "/images/crop-onion.svg",
    "wheat": "/images/crop-wheat.svg",
    "cotton": "/images/crop-cotton.svg",
    "sugarcane": "/images/crop-sugarcane.svg",
    "maize": "/images/crop-maize.svg",
    "potato": "/images/crop-potato.svg",
    "groundnut": "/images/crop-groundnut.svg",
    "chilli": "/images/crop-chilli.svg",
}


@products_bp.route("", methods=["GET"])
def list_products():
    search = (request.args.get("search") or "").strip()
    category = (request.args.get("category") or "").strip()
    location = (request.args.get("location") or "").strip()
    quality = (request.args.get("quality") or "").strip()
    status = (request.args.get("status") or "open").strip().lower()
    sort = (request.args.get("sort") or "newest").strip()
    min_price = request.args.get("min_price")
    max_price = request.args.get("max_price")

    query = ProductListing.query
    if status and status != "all":
        query = query.filter(ProductListing.status == status)
    if search:
        like = f"%{search}%"
        query = query.filter(
            (ProductListing.crop_name.ilike(like))
            | (ProductListing.description.ilike(like))
            | (ProductListing.district.ilike(like))
        )
    if category and category.lower() != "all":
        query = query.filter(ProductListing.category.ilike(category))
    if location and location.lower() != "all":
        like_loc = f"%{location}%"
        query = query.filter(
            (ProductListing.district.ilike(like_loc))
            | (ProductListing.state.ilike(like_loc))
        )
    if quality and quality.lower() != "all":
        query = query.filter(ProductListing.quality_grade.ilike(quality))

    if min_price:
        try:
            query = query.filter(ProductListing.min_price >= float(min_price))
        except ValueError:
            pass
    if max_price:
        try:
            query = query.filter(ProductListing.min_price <= float(max_price))
        except ValueError:
            pass

    if sort == "price_asc":
        query = query.order_by(ProductListing.min_price.asc())
    elif sort == "price_desc":
        query = query.order_by(ProductListing.min_price.desc())
    elif sort == "highest_bid":
        query = query.order_by(ProductListing.current_highest_bid.desc())
    else:
        query = query.order_by(ProductListing.created_at.desc())

    items = query.all()
    return jsonify({"listings": [p.to_dict() for p in items], "total": len(items)})


@products_bp.route("/<int:listing_id>", methods=["GET"])
def get_product(listing_id):
    listing = db.session.get(ProductListing, listing_id)
    if not listing:
        return jsonify({"error": "Crop listing not found."}), 404
    return jsonify({"listing": listing.to_dict(include_bids=True)})


@products_bp.route("", methods=["POST"])
@role_required("farmer")
def create_product():
    user = get_current_user()
    if request.content_type and "multipart/form-data" in request.content_type:
        data = request.form
    else:
        data = request.get_json(silent=True) or {}

    crop_name = (data.get("crop_name") or "").strip()
    category = (data.get("category") or "Vegetables").strip()
    unit = (data.get("unit") or "quintal").strip().lower()
    quality_grade = (data.get("quality_grade") or "Grade A").strip()
    harvest_date = (data.get("harvest_date") or "2026-12-01").strip()
    state = (data.get("state") or (user.farmer_profile.state if user.farmer_profile else "Karnataka")).strip()
    district = (data.get("district") or (user.farmer_profile.district if user.farmer_profile else "Shivamogga")).strip()
    delivery_info = (data.get("delivery_info") or "Farm gate pickup or buyer transport").strip()
    description = (data.get("description") or "").strip()

    if len(crop_name) < 2:
        return jsonify({"error": "Crop name is required."}), 400
    if unit not in {"kg", "quintal", "tonne"}:
        return jsonify({"error": "Unit must be kg, quintal, or tonne."}), 400

    try:
        quantity = parse_positive_float(data.get("quantity"), "Quantity")
        min_price = parse_positive_float(data.get("min_price"), "Minimum acceptable price")
        expected_price = parse_positive_float(
            data.get("expected_price") or min_price, "Expected price"
        )
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    if expected_price < min_price:
        return jsonify({"error": "Expected price must be greater than or equal to minimum acceptable price."}), 400

    # Handle optional image upload safely
    image_url = (data.get("image_url") or "").strip()
    uploaded = request.files.get("image") if request.files else None
    if uploaded and uploaded.filename:
        if not allowed_file(uploaded.filename):
            return jsonify({"error": "Unsupported image format. Allowed: png, jpg, jpeg, webp."}), 400
        fname = f"{uuid.uuid4().hex}_{safe_filename(uploaded.filename)}"
        save_path = os.path.join(current_app.config["UPLOAD_FOLDER"], fname)
        uploaded.save(save_path)
        image_url = f"/uploads/{fname}"

    if not image_url:
        image_url = DEFAULT_CROP_IMAGES.get(crop_name.lower(), "/images/crop-rice.svg")

    listing = ProductListing(
        farmer_id=user.id,
        crop_name=crop_name,
        category=category,
        image_url=image_url,
        quantity=quantity,
        unit=unit,
        quality_grade=quality_grade,
        harvest_date=harvest_date,
        min_price=min_price,
        expected_price=expected_price,
        current_highest_bid=0.0,
        bid_count=0,
        state=state,
        district=district,
        delivery_info=delivery_info,
        description=description or f"Fresh {crop_name} ({quality_grade}) directly from {district}, {state}.",
        status="open",
    )
    db.session.add(listing)
    db.session.flush()

    rules = get_reward_rules()
    award_points(
        user.id,
        rules.get("create_listing", 10),
        f"Published crop listing #{listing.id} ({crop_name})",
        action_key=f"listing_{listing.id}",
        notify=True,
    )

    db.session.commit()
    return (
        jsonify(
            {
                "message": "Crop listing published successfully.",
                "listing": listing.to_dict(),
            }
        ),
        201,
    )


@products_bp.route("/<int:listing_id>", methods=["PUT"])
@role_required("farmer", "admin")
def update_product(listing_id):
    user = get_current_user()
    listing = db.session.get(ProductListing, listing_id)
    if not listing:
        return jsonify({"error": "Crop listing not found."}), 404

    if user.role != "admin" and listing.farmer_id != user.id:
        return jsonify({"error": "Only the listing owner can manage this listing."}), 403

    data = request.get_json(silent=True) or {}
    if "status" in data and data["status"] in {"open", "closed", "cancelled"}:
        if listing.accepted_bid_id and data["status"] == "open":
            return jsonify({"error": "Cannot reopen a listing with an accepted bid."}), 400
        listing.status = data["status"]

    if "description" in data:
        listing.description = str(data["description"]).strip()
    if "delivery_info" in data:
        listing.delivery_info = str(data["delivery_info"]).strip()

    db.session.commit()
    return jsonify({"message": "Listing updated.", "listing": listing.to_dict()})
