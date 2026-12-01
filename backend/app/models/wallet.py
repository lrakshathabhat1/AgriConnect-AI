from datetime import datetime, timezone
from app.extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class Wallet(db.Model):
    __tablename__ = "wallets"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False, index=True)
    balance = db.Column(db.Float, default=0.0, nullable=False)
    currency = db.Column(db.String(10), default="INR", nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    user = db.relationship("User", back_populates="wallet")
    transactions = db.relationship(
        "WalletTransaction",
        back_populates="wallet",
        order_by="desc(WalletTransaction.created_at)",
        cascade="all, delete-orphan",
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "balance": round(self.balance, 2),
            "currency": self.currency,
            "is_sandbox": True,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class WalletTransaction(db.Model):
    __tablename__ = "wallet_transactions"

    id = db.Column(db.Integer, primary_key=True)
    wallet_id = db.Column(db.Integer, db.ForeignKey("wallets.id"), nullable=False, index=True)
    tx_type = db.Column(db.String(20), nullable=False)  # credit | debit | refund
    amount = db.Column(db.Float, nullable=False)
    balance_after = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(255), nullable=False)
    payment_method = db.Column(db.String(60), default="Simulated Sandbox", nullable=False)
    reference_code = db.Column(db.String(50), unique=True, nullable=False, index=True)
    idempotency_key = db.Column(db.String(80), unique=True, nullable=True)
    status = db.Column(db.String(20), default="completed", nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    wallet = db.relationship("Wallet", back_populates="transactions")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "wallet_id": self.wallet_id,
            "tx_type": self.tx_type,
            "amount": round(self.amount, 2),
            "balance_after": round(self.balance_after, 2),
            "description": self.description,
            "payment_method": self.payment_method,
            "reference_code": self.reference_code,
            "status": self.status,
            "is_simulated": True,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
