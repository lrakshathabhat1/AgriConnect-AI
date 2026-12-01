from datetime import datetime, timezone
from app.extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class RewardAccount(db.Model):
    __tablename__ = "reward_accounts"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False, index=True)
    available_points = db.Column(db.Integer, default=0, nullable=False)
    total_earned = db.Column(db.Integer, default=0, nullable=False)
    total_redeemed = db.Column(db.Integer, default=0, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    user = db.relationship("User", back_populates="reward_account")
    transactions = db.relationship(
        "RewardTransaction",
        back_populates="account",
        order_by="desc(RewardTransaction.created_at)",
        cascade="all, delete-orphan",
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "available_points": self.available_points,
            "total_earned": self.total_earned,
            "total_redeemed": self.total_redeemed,
            "credit_note": "Platform loyalty credits only (not loans or cash credit).",
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class RewardTransaction(db.Model):
    __tablename__ = "reward_transactions"
    __table_args__ = (
        db.UniqueConstraint("reward_account_id", "action_key", name="uq_reward_account_action_key"),
    )

    id = db.Column(db.Integer, primary_key=True)
    reward_account_id = db.Column(db.Integer, db.ForeignKey("reward_accounts.id"), nullable=False, index=True)
    tx_type = db.Column(db.String(20), nullable=False)  # earn | redeem
    points = db.Column(db.Integer, nullable=False)
    reason = db.Column(db.String(255), nullable=False)
    action_key = db.Column(db.String(100), nullable=True)  # prevents duplicate reward credits
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    account = db.relationship("RewardAccount", back_populates="transactions")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "reward_account_id": self.reward_account_id,
            "tx_type": self.tx_type,
            "points": self.points,
            "reason": self.reason,
            "action_key": self.action_key,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
