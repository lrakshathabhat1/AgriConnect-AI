import json
from datetime import datetime, timezone
from app.extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class Equipment(db.Model):
    __tablename__ = "equipment"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False, index=True)
    category = db.Column(db.String(80), nullable=False, index=True)
    price = db.Column(db.Float, nullable=False)
    discount_percent = db.Column(db.Float, default=0.0, nullable=False)
    sponsor_label = db.Column(db.String(150), default="", nullable=False)
    company_offer_text = db.Column(db.String(255), default="", nullable=False)
    image_url = db.Column(db.String(255), default="", nullable=False)
    description = db.Column(db.Text, default="", nullable=False)
    specifications_json = db.Column(db.Text, default="{}", nullable=False)
    stock = db.Column(db.Integer, default=25, nullable=False)
    reward_eligible = db.Column(db.Boolean, default=True, nullable=False)
    max_reward_discount_points = db.Column(db.Integer, default=200, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    def discounted_price(self) -> float:
        return round(self.price * (1.0 - (self.discount_percent or 0.0) / 100.0), 2)

    def to_dict(self) -> dict:
        try:
            specs = json.loads(self.specifications_json or "{}")
        except json.JSONDecodeError:
            specs = {}

        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "price": self.price,
            "discount_percent": self.discount_percent,
            "discounted_price": self.discounted_price(),
            "sponsor_label": self.sponsor_label,
            "company_offer_text": self.company_offer_text,
            "image_url": self.image_url,
            "description": self.description,
            "specifications": specs,
            "stock": self.stock,
            "reward_eligible": self.reward_eligible,
            "max_reward_discount_points": self.max_reward_discount_points,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class EquipmentOrder(db.Model):
    __tablename__ = "equipment_orders"

    id = db.Column(db.Integer, primary_key=True)
    order_code = db.Column(db.String(40), unique=True, nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    total_mrp = db.Column(db.Float, nullable=False)
    sponsor_discount = db.Column(db.Float, default=0.0, nullable=False)
    reward_points_used = db.Column(db.Integer, default=0, nullable=False)
    reward_discount_amount = db.Column(db.Float, default=0.0, nullable=False)
    final_amount = db.Column(db.Float, nullable=False)
    payment_method = db.Column(db.String(50), default="Simulated Demo Checkout", nullable=False)
    status = db.Column(
        db.String(30), default="confirmed", nullable=False
    )  # confirmed | packed | shipped | delivered | cancelled
    shipping_address = db.Column(db.String(255), nullable=False)
    items_json = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    user = db.relationship("User", foreign_keys=[user_id])

    def to_dict(self) -> dict:
        try:
            items = json.loads(self.items_json or "[]")
        except json.JSONDecodeError:
            items = []

        return {
            "id": self.id,
            "order_code": self.order_code,
            "user_id": self.user_id,
            "buyer_name": self.user.name if self.user else None,
            "total_mrp": round(self.total_mrp, 2),
            "sponsor_discount": round(self.sponsor_discount, 2),
            "reward_points_used": self.reward_points_used,
            "reward_discount_amount": round(self.reward_discount_amount, 2),
            "final_amount": round(self.final_amount, 2),
            "payment_method": self.payment_method,
            "status": self.status,
            "shipping_address": self.shipping_address,
            "items": items,
            "is_simulated": True,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
