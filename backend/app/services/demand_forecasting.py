from app.services.market_analysis import MarketDataProvider


def forecast_crop_price(crop_name: str):
    """
    Lightweight local time-series forecasting using ordinary least squares (OLS)
    linear regression on seeded historical modal prices.
    Clearly reports sample-data limitations.
    """
    series = MarketDataProvider.get_historical_series(crop_name)
    if not series:
        return {
            "crop_name": crop_name,
            "current_price": None,
            "predicted_price_7d": None,
            "predicted_price_14d": None,
            "change_percent": 0.0,
            "trend_direction": "insufficient_data",
            "demand_index": 0,
            "recommendation": "Insufficient historical sample records for this crop.",
            "confidence": "Low",
            "limitations": "No historical sample records found for this crop.",
            "is_simulated": True,
        }

    prices = [pt["modal_price"] for pt in series]
    demands = [pt["demand_index"] for pt in series]
    n = len(prices)
    current_price = prices[-1]
    latest_demand = demands[-1]

    if n >= 2:
        x_vals = list(range(n))
        x_mean = sum(x_vals) / n
        y_mean = sum(prices) / n
        numerator = sum((x - x_mean) * (y - y_mean) for x, y in zip(x_vals, prices))
        denominator = sum((x - x_mean) ** 2 for x in x_vals) or 1.0
        slope = numerator / denominator
        intercept = y_mean - slope * x_mean

        # Project 1 step (~7 days) and 2 steps (~14 days) ahead
        pred_7d = round(max(100.0, intercept + slope * n), 2)
        pred_14d = round(max(100.0, intercept + slope * (n + 1)), 2)
    else:
        slope = 0.0
        pred_7d = current_price
        pred_14d = current_price

    change_pct = round(((pred_7d - current_price) / current_price) * 100.0, 2) if current_price else 0.0

    if change_pct >= 2.0:
        trend = "rising"
        recommendation = (
            f"Upward price momentum (+{change_pct}%). Consider holding 3-7 days or setting "
            f"expected price near ₹{pred_7d}/quintal while comparing live buyer bids."
        )
    elif change_pct <= -2.0:
        trend = "softening"
        recommendation = (
            f"Slight softening projected ({change_pct}%). Selling promptly or accepting competitive "
            f"live bids near ₹{current_price}/quintal helps lock in current value."
        )
    else:
        trend = "stable"
        recommendation = (
            f"Stable market trend ({change_pct:+.2f}%). List now and let multiple buyers compete "
            f"to beat the current sample modal price of ₹{current_price}/quintal."
        )

    # Compute simple variance-based confidence label
    spread = (max(prices) - min(prices)) / (sum(prices) / n) if sum(prices) else 0
    if n >= 5 and spread < 0.18:
        confidence = "Medium-High (sample trend)"
    elif n >= 3:
        confidence = "Medium (sample trend)"
    else:
        confidence = "Low (limited points)"

    return {
        "crop_name": crop_name,
        "current_price": current_price,
        "predicted_price_7d": pred_7d,
        "predicted_price_14d": pred_14d,
        "change_percent": change_pct,
        "trend_direction": trend,
        "demand_index": latest_demand,
        "recommendation": recommendation,
        "confidence": confidence,
        "limitations": (
            "Prototype forecast computed locally via OLS linear trend over simulated historical "
            "sample data. Not a live Agmarknet/eNAM feed or financial guarantee."
        ),
        "is_simulated": True,
    }
