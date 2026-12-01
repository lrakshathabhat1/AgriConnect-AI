from flask import current_app
from app.extensions import db
from app.models.reward import RewardAccount, RewardTransaction
from app.models.user import Notification


def get_or_create_reward_account(user_id: int) -> RewardAccount:
    account = RewardAccount.query.filter_by(user_id=user_id).first()
    if not account:
        account = RewardAccount(user_id=user_id, available_points=0, total_earned=0, total_redeemed=0)
        db.session.add(account)
        db.session.flush()
    return account


def award_points(user_id: int, points: int, reason: str, action_key: str, notify: bool = True):
    """
    Safely credit loyalty points to a farmer's reward account.
    Uses unique action_key per account to prevent duplicate credits.
    Returns (account, created_tx_or_None).
    """
    if points <= 0:
        return get_or_create_reward_account(user_id), None

    account = get_or_create_reward_account(user_id)
    if action_key:
        existing = RewardTransaction.query.filter_by(
            reward_account_id=account.id, action_key=action_key
        ).first()
        if existing:
            return account, None

    tx = RewardTransaction(
        reward_account_id=account.id,
        tx_type="earn",
        points=points,
        reason=reason,
        action_key=action_key,
    )
    account.available_points += points
    account.total_earned += points
    db.session.add(tx)

    if notify:
        db.session.add(
            Notification(
                user_id=user_id,
                title="Reward Points Earned",
                message=f"You earned {points} AgriConnect loyalty points: {reason}",
                category="reward",
            )
        )

    return account, tx


def redeem_points(user_id: int, points: int, reason: str, action_key: str = None):
    """
    Validate and redeem loyalty points for equipment discounts.
    Raises ValueError if points exceed available balance or are invalid.
    """
    if points <= 0:
        raise ValueError("Redemption points must be greater than zero.")

    account = get_or_create_reward_account(user_id)
    if account.available_points < points:
        raise ValueError(
            f"Insufficient reward points. Available: {account.available_points}, requested: {points}."
        )

    if action_key:
        existing = RewardTransaction.query.filter_by(
            reward_account_id=account.id, action_key=action_key
        ).first()
        if existing:
            return account, existing

    tx = RewardTransaction(
        reward_account_id=account.id,
        tx_type="redeem",
        points=points,
        reason=reason,
        action_key=action_key,
    )
    account.available_points -= points
    account.total_redeemed += points
    db.session.add(tx)

    db.session.add(
        Notification(
            user_id=user_id,
            title="Reward Points Redeemed",
            message=f"Redeemed {points} loyalty points for: {reason}",
            category="reward",
        )
    )
    return account, tx


def get_reward_rules():
    return current_app.config.get(
        "REWARD_RULES",
        {
            "profile_complete": 50,
            "create_listing": 10,
            "completed_transaction": 100,
            "point_value_inr": 1.0,
        },
    )
