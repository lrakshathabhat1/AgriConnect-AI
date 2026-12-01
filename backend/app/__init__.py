import os
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from flask_socketio import join_room, leave_room
from app.config import Config
from app.extensions import db, jwt, socketio
from app.seed import seed_database


def create_app(test_config=None):
    flask_app = Flask(__name__)
    flask_app.config.from_object(Config)
    if test_config:
        flask_app.config.update(test_config)

    os.makedirs(flask_app.config["UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(flask_app.config["INSTANCE_DIR"], exist_ok=True)

    CORS(
        flask_app,
        resources={r"/api/*": {"origins": flask_app.config["CORS_ORIGINS"]}},
        supports_credentials=True,
    )

    db.init_app(flask_app)
    jwt.init_app(flask_app)
    socketio.init_app(flask_app, cors_allowed_origins="*")

    # Register blueprints
    from app.routes import (
        auth_bp,
        farmers_bp,
        buyers_bp,
        products_bp,
        bidding_bp,
        transactions_bp,
        wallet_bp,
        rewards_bp,
        marketplace_bp,
        intelligence_bp,
        assistant_bp,
        admin_bp,
    )

    flask_app.register_blueprint(auth_bp, url_prefix="/api/auth")
    flask_app.register_blueprint(farmers_bp, url_prefix="/api/farmers")
    flask_app.register_blueprint(buyers_bp, url_prefix="/api/buyers")
    flask_app.register_blueprint(products_bp, url_prefix="/api/products")
    flask_app.register_blueprint(bidding_bp, url_prefix="/api/bidding")
    flask_app.register_blueprint(transactions_bp, url_prefix="/api/transactions")
    flask_app.register_blueprint(wallet_bp, url_prefix="/api/wallet")
    flask_app.register_blueprint(rewards_bp, url_prefix="/api/rewards")
    flask_app.register_blueprint(marketplace_bp, url_prefix="/api/equipment")
    flask_app.register_blueprint(intelligence_bp, url_prefix="/api/intelligence")
    flask_app.register_blueprint(assistant_bp, url_prefix="/api/assistant")
    flask_app.register_blueprint(admin_bp, url_prefix="/api/admin")

    @flask_app.route("/api/health", methods=["GET"])
    def health_check():
        return jsonify({"status": "ok", "service": "AgriConnect AI Backend"})

    @flask_app.route("/uploads/<path:filename>", methods=["GET"])
    def uploaded_file(filename):
        return send_from_directory(flask_app.config["UPLOAD_FOLDER"], filename)

    # JWT error handlers
    @jwt.unauthorized_loader
    def handle_missing_jwt(err):
        return jsonify({"error": "Authentication required. Please log in."}), 401

    @jwt.invalid_token_loader
    def handle_invalid_jwt(err):
        return jsonify({"error": "Invalid authentication token."}), 401

    @jwt.expired_token_loader
    def handle_expired_jwt(jwt_header, jwt_payload):
        return jsonify({"error": "Session expired. Please log in again."}), 401

    # Generic JSON error handlers
    @flask_app.errorhandler(404)
    def not_found(err):
        return jsonify({"error": "Resource not found."}), 404

    @flask_app.errorhandler(413)
    def payload_too_large(err):
        return jsonify({"error": "Uploaded file exceeds 5 MB limit."}), 413

    # Socket.IO room handlers for live bidding and user notifications
    @socketio.on("join_listing")
    def on_join_listing(data):
        listing_id = (data or {}).get("listing_id")
        if listing_id:
            join_room(f"listing_{listing_id}")

    @socketio.on("leave_listing")
    def on_leave_listing(data):
        listing_id = (data or {}).get("listing_id")
        if listing_id:
            leave_room(f"listing_{listing_id}")

    @socketio.on("join_user")
    def on_join_user(data):
        user_id = (data or {}).get("user_id")
        if user_id:
            join_room(f"user_{user_id}")

    with flask_app.app_context():
        from app import models as _models  # noqa: F401
        db.create_all()
        if flask_app.config.get("AUTO_SEED_DEMO_DATA", True):
            seed_database()

    return flask_app
