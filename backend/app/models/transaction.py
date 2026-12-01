from datetime import datetime, timezone
from app.extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class Transaction(db.Model):
    __tablename__ = "transactions"

    id = db.Column(db.Integer, primary_key=True)
    reference_code = db.Column(db.String(40), unique=True, nullable=False, index=True)
    listing_id = db.Column(db.Integer, db.ForeignKey("product_listings.id"), nullable=False, index=True)
    bid_id = db.Column(db.Integer, db.ForeignKey("bids.id"), unique=True, nullable=False)
    farmer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    buyer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    crop_name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(20), nullable=False)
    agreed_price_per_unit = db.Column(db.Float, nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    payment_status = db.Column(
        db.String(20), default="pending", nullable=False
    )  # pending | paid | refunded
    transaction_status = db.Column(
        db.String(30), default="pending_payment", nullable=False
    )  # pending_payment | completed | cancelled
    payment_method = db.Column(db.String(40), default="demo_wallet", nullable=False)
    receipt_notes = db.Column(db.String(255), default="Simulated Hackathon Sandbox Settlement", nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    paid_at = db.Column(db.DateTime, nullable=True)

    farmer = db.relationship("User", foreign_keys=[farmer_id])
    buyer = db.relationship("User", foreign_keys=[buyer_id])
    listing = db.relationship("ProductListing", foreign_keys=[listing_id])
    bid = db.relationship("Bid", foreign_keys=[bid_id])

    def to_dict(self) -> dict:
        bp = self.buyer.buyer_profile if self.buyer else None
        fp = self.farmer.farmer_profile if self.farmer else None
        return {
            "id": self.id,
            "reference_code": self.reference_code,
            "listing_id": self.listing_id,
            "bid_id": self.bid_id,
            "farmer_id": self.farmer_id,
            "farmer_name": self.farmer.name if self.farmer else None,
            "farmer_location": f"{fp.district}, {fp.state}" if fp else "",
            "buyer_id": self.buyer_id,
            "buyer_name": self.buyer.name if self.buyer else None,
            "buyer_business": bp.business_name if bp else (self.buyer.name if self.buyer else ""),
            "crop_name": self.crop_name,
            "quantity": self.quantity,
            "unit": self.unit,
            "agreed_price_per_unit": self.agreed_price_per_unit,
            "total_amount": self.total_amount,
            "payment_status": self.payment_status,
            "transaction_status": self.transaction_status,
            "payment_method": self.payment_method,
            "receipt_notes": self.receipt_notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "paid_at": self.paid_at.isoformat() if self.paid_at else None,
        }
