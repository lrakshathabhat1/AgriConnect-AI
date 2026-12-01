from datetime import datetime, timezone
from app.extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class ProductListing(db.Model):
    __tablename__ = "product_listings"

    id = db.Column(db.Integer, primary_key=True)
    farmer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    crop_name = db.Column(db.String(100), nullable=False, index=True)
    category = db.Column(db.String(60), nullable=False, index=True)
    image_url = db.Column(db.String(255), default="", nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(20), default="quintal", nullable=False)  # kg | quintal | tonne
    quality_grade = db.Column(db.String(40), default="Grade A", nullable=False)
    harvest_date = db.Column(db.String(30), nullable=False)
    min_price = db.Column(db.Float, nullable=False)
    expected_price = db.Column(db.Float, nullable=False)
    current_highest_bid = db.Column(db.Float, default=0.0, nullable=False)
    bid_count = db.Column(db.Integer, default=0, nullable=False)
    state = db.Column(db.String(80), nullable=False, index=True)
    district = db.Column(db.String(80), nullable=False, index=True)
    delivery_info = db.Column(db.String(255), default="Farm gate pickup or buyer transport", nullable=False)
    description = db.Column(db.Text, default="", nullable=False)
    status = db.Column(db.String(20), default="open", nullable=False, index=True)  # open | closed | cancelled
    accepted_bid_id = db.Column(db.Integer, nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    farmer = db.relationship("User", foreign_keys=[farmer_id])
    bids = db.relationship(
        "Bid",
        back_populates="listing",
        order_by="desc(Bid.amount), desc(Bid.created_at)",
        cascade="all, delete-orphan",
    )

    def to_dict(self, include_bids: bool = False) -> dict:
        farmer_info = None
        if self.farmer:
            fp = self.farmer.farmer_profile
            farmer_info = {
                "id": self.farmer.id,
                "name": self.farmer.name,
                "mobile": self.farmer.mobile,
                "district": fp.district if fp else self.district,
                "state": fp.state if fp else self.state,
                "village": fp.village if fp else "",
                "farmer_type": fp.farmer_type if fp else "Farmer",
            }

        data = {
            "id": self.id,
            "farmer_id": self.farmer_id,
            "farmer": farmer_info,
            "crop_name": self.crop_name,
            "category": self.category,
            "image_url": self.image_url,
            "quantity": self.quantity,
            "unit": self.unit,
            "quality_grade": self.quality_grade,
            "harvest_date": self.harvest_date,
            "min_price": self.min_price,
            "expected_price": self.expected_price,
            "current_highest_bid": self.current_highest_bid,
            "bid_count": self.bid_count,
            "state": self.state,
            "district": self.district,
            "delivery_info": self.delivery_info,
            "description": self.description,
            "status": self.status,
            "accepted_bid_id": self.accepted_bid_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_bids:
            data["bids"] = [b.to_dict() for b in self.bids]
        return data


class MarketPriceHistory(db.Model):
    __tablename__ = "market_price_history"

    id = db.Column(db.Integer, primary_key=True)
    crop_name = db.Column(db.String(80), nullable=False, index=True)
    market_name = db.Column(db.String(120), nullable=False)
    state = db.Column(db.String(80), nullable=False)
    district = db.Column(db.String(80), nullable=False, index=True)
    modal_price = db.Column(db.Float, nullable=False)
    min_price = db.Column(db.Float, nullable=False)
    max_price = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(20), default="quintal", nullable=False)
    demand_index = db.Column(db.Float, default=72.0, nullable=False)
    recorded_date = db.Column(db.String(20), nullable=False, index=True)
    is_simulated = db.Column(db.Boolean, default=True, nullable=False)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "crop_name": self.crop_name,
            "market_name": self.market_name,
            "state": self.state,
            "district": self.district,
            "modal_price": self.modal_price,
            "min_price": self.min_price,
            "max_price": self.max_price,
            "unit": self.unit,
            "demand_index": self.demand_index,
            "recorded_date": self.recorded_date,
            "is_simulated": self.is_simulated,
        }
