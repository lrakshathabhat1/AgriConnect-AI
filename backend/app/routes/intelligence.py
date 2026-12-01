from flask import Blueprint, request, jsonify
from app.services.market_analysis import MarketDataProvider
from app.services.demand_forecasting import forecast_crop_price
from app.services.recommendation import recommend_markets

intelligence_bp = Blueprint("intelligence", __name__)


@intelligence_bp.route("/overview", methods=["GET"])
def overview():
    comparisons = MarketDataProvider.get_crop_comparison()
    crops = MarketDataProvider.get_all_crops()
    highlights = MarketDataProvider.get_platform_listing_highlights()

    forecasts = [forecast_crop_price(c) for c in crops[:6]]
    return jsonify(
        {
            "crops": crops,
            "comparisons": comparisons,
            "platform_highlights": highlights,
            "forecasts": forecasts,
            "data_source": MarketDataProvider.source_name,
            "is_live_feed": MarketDataProvider.is_live_feed,
            "disclaimer": (
                "All market prices and demand forecasts in this dashboard are generated from a "
                "simulated historical sample dataset for prototype demonstration, not live Agmarknet or eNAM feeds."
            ),
        }
    )


@intelligence_bp.route("/crop/<crop_name>", methods=["GET"])
def crop_intelligence(crop_name):
    district = (request.args.get("district") or "").strip() or None
    quantity_raw = request.args.get("quantity")
    quantity = None
    if quantity_raw:
        try:
            quantity = float(quantity_raw)
        except ValueError:
            quantity = None

    history = MarketDataProvider.get_historical_series(crop_name)
    markets = MarketDataProvider.get_market_wise_table(crop_name=crop_name)
    recommendation = recommend_markets(crop_name, farmer_district=district, quantity=quantity)
    forecast = forecast_crop_price(crop_name)

    return jsonify(
        {
            "crop_name": crop_name,
            "historical_series": history,
            "market_table": markets,
            "forecast": forecast,
            "recommendation": recommendation,
            "is_simulated": True,
        }
    )
