from app.models.product import ProductListing
from app.models.equipment import Equipment
from app.services.market_analysis import MarketDataProvider
from app.services.demand_forecasting import forecast_crop_price


def recommend_markets(crop_name: str, farmer_district: str = None, quantity: float = None):
    """Recommend best markets for a given crop, considering modal price & demand index."""
    market_rows = MarketDataProvider.get_market_wise_table(crop_name=crop_name)
    if not market_rows:
        return {
            "crop_name": crop_name,
            "recommended_markets": [],
            "message": f"No sample market data found for {crop_name}.",
            "is_simulated": True,
        }

    scored = []
    for row in market_rows:
        local_bonus = 5.0 if farmer_district and farmer_district.lower() in row["district"].lower() else 0.0
        score = round(row["modal_price"] * 0.02 + row["demand_index"] * 0.7 + local_bonus, 2)
        estimated_gross = round(row["modal_price"] * quantity, 2) if quantity else None
        scored.append(
            {
                **row,
                "suitability_score": score,
                "is_local_district": local_bonus > 0,
                "estimated_gross_value": estimated_gross,
            }
        )

    scored.sort(key=lambda x: x["suitability_score"], reverse=True)
    forecast = forecast_crop_price(crop_name)

    return {
        "crop_name": crop_name,
        "recommended_markets": scored[:5],
        "top_market": scored[0],
        "forecast_summary": forecast,
        "is_simulated": True,
    }


def recommend_crops_for_buyer(buyer_district: str = None, limit: int = 4):
    """Recommend open marketplace listings for a buyer."""
    listings = ProductListing.query.filter_by(status="open").all()
    if not listings:
        return []

    scored = []
    for item in listings:
        district_match = (
            15.0
            if buyer_district and buyer_district.lower() in item.district.lower()
            else 0.0
        )
        # Value ratio: expected vs min price + active interest
        competitiveness = 10.0 if item.bid_count > 0 else 5.0
        score = district_match + competitiveness + (10.0 if "A" in item.quality_grade else 4.0)
        scored.append((score, item))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [pair[1].to_dict() for pair in scored[:limit]]


def recommend_equipment_for_farmer(main_crops: str = "", available_points: int = 0, limit: int = 4):
    """Recommend relevant tools/inputs matching farmer's crops and reward eligibility."""
    items = Equipment.query.filter_by(is_active=True).all()
    crop_tokens = [c.strip().lower() for c in (main_crops or "").split(",") if c.strip()]

    scored = []
    for eq in items:
        text = f"{eq.name} {eq.category} {eq.description}".lower()
        crop_hits = sum(20 for token in crop_tokens if token in text)
        reward_bonus = 10 if (eq.reward_eligible and available_points >= 50) else 0
        discount_bonus = eq.discount_percent or 0
        scored.append((crop_hits + reward_bonus + discount_bonus, eq))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [pair[1].to_dict() for pair in scored[:limit]]
