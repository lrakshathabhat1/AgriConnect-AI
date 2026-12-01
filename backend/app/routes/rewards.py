from flask import Blueprint, jsonify
from app.extensions import db
from app.models.reward import RewardTransaction
from app.services.reward_engine import get_or_create_reward_account, get_reward_rules
from app.utils.decorators import role_required, get_current_user

rewards_bp = Blueprint("rewards", __name__)


@rewards_bp.route("", methods=["GET"])
@role_required("farmer", "admin")
def get_rewards():
    user = get_current_user()
    account = get_or_create_reward_account(user.id)
    db.session.commit()

    history = (
        RewardTransaction.query.filter_by(reward_account_id=account.id)
        .order_by(RewardTransaction.created_at.desc())
        .all()
    )
    return jsonify(
        {
            "account": account.to_dict(),
            "rules": get_reward_rules(),
            "history": [h.to_dict() for h in history],
        }
    )
