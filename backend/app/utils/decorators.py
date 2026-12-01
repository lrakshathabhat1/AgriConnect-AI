from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from app.extensions import db
from app.models.user import User


def get_current_user():
    identity = get_jwt_identity()
    if identity is None:
        return None
    try:
        user_id = int(identity)
    except (TypeError, ValueError):
        return None
    return db.session.get(User, user_id)


def role_required(*allowed_roles):
    """Verify JWT, ensure user exists and is active, and check role authorization."""

    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            verify_jwt_in_request()
            user = get_current_user()
            if not user:
                return jsonify({"error": "Authenticated user not found."}), 401
            if not user.is_active:
                return jsonify({"error": "Account is deactivated. Contact administrator."}), 403
            if allowed_roles and user.role not in allowed_roles:
                return (
                    jsonify(
                        {
                            "error": f"Access forbidden. Required role: {', '.join(allowed_roles)}."
                        }
                    ),
                    403,
                )
            return fn(*args, **kwargs)

        return decorator

    return wrapper
