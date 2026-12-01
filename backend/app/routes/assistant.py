from flask import Blueprint, request, jsonify
from flask_jwt_extended import verify_jwt_in_request
from app.services.ai_agent import ask_agrisathi
from app.utils.decorators import get_current_user

assistant_bp = Blueprint("assistant", __name__)


@assistant_bp.route("/ask", methods=["POST"])
def ask():
    user = None
    try:
        verify_jwt_in_request(optional=True)
        user = get_current_user()
    except Exception:
        user = None

    data = request.get_json(silent=True) or {}
    query = (data.get("query") or data.get("message") or "").strip()
    language = (
        data.get("language")
        or (user.preferred_language if user else "en")
        or "en"
    ).strip()

    if not query:
        return jsonify({"error": "Please enter a question for AgriSathi AI."}), 400

    result = ask_agrisathi(query=query, user=user, language=language)
    return jsonify(result)
