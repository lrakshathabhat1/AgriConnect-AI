from datetime import datetime, timezone
from app.extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class Bid(db.Model):
    __tablename__ = "bids"

    id = db.Column(db.Integer, primary_key=True)
    listing_id = db.Column(db.Integer, db.ForeignKey("product_listings.id"), nullable=False, index=True)
    buyer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    amount = db.Column(db.Float, nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    delivery_notes = db.Column(db.String(255), default="", nullable=False)
    status = db.Column(
        db.String(20), default="active", nullable=False, index=True
    )  # active | outbid | accepted | rejected
    idempotency_key = db.Column(db.String(80), unique=True, nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    listing = db.relationship("ProductListing", back_populates="bids")
    buyer = db.relationship("User", foreign_keys=[buyer_id])

    def to_dict(self) -> dict:
        buyer_info = None
        if self.buyer:
            bp = self.buyer.buyer_profile
            buyer_info = {
                "id": self.buyer.id,
                "name": self.buyer.name,
                "business_name": bp.business_name if bp else self.buyer.name,
                "buyer_type": bp.buyer_type if bp else "Buyer",
                "location": bp.location if bp else "",
            }

        return {
            "id": self.id,
            "listing_id": self.listing_id,
            "crop_name": self.listing.crop_name if self.listing else None,
            "unit": self.listing.unit if self.listing else None,
            "listing_status": self.listing.status if self.listing else None,
            "buyer_id": self.buyer_id,
            "buyer": buyer_info,
            "amount": self.amount,
            "quantity": self.quantity,
            "total_value": round(self.amount * self.quantity, 2),
            "delivery_notes": self.delivery_notes,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
