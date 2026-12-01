from collections import defaultdict
from app.models.product import MarketPriceHistory, ProductListing


class MarketDataProvider:
    """
    Abstraction layer for agricultural market price data.
    Currently reads simulated demonstration data from SQLite.
    Designed so Agmarknet or data.gov.in API adapters can be swapped in later.
    """

    source_name = "Simulated Demonstration Market Dataset (Karnataka & National Sample)"
    is_live_feed = False

    @staticmethod
    def get_all_crops():
        rows = (
            MarketPriceHistory.query.with_entities(MarketPriceHistory.crop_name)
            .distinct()
            .order_by(MarketPriceHistory.crop_name)
            .all()
        )
        return [r[0] for r in rows]

    @staticmethod
    def get_crop_comparison():
        """Compare latest modal prices and demand index per crop across markets."""
        rows = MarketPriceHistory.query.order_by(
            MarketPriceHistory.crop_name, MarketPriceHistory.recorded_date.desc()
        ).all()

        latest_by_crop_market = {}
        for row in rows:
            key = (row.crop_name, row.market_name)
            if key not in latest_by_crop_market:
                latest_by_crop_market[key] = row

        grouped = defaultdict(list)
        for (_, _), row in latest_by_crop_market.items():
            grouped[row.crop_name].append(row)

        comparisons = []
        for crop_name, market_rows in sorted(grouped.items()):
            avg_modal = round(
                sum(r.modal_price for r in market_rows) / len(market_rows), 2
            )
            best_market = max(market_rows, key=lambda r: r.modal_price)
            lowest_market = min(market_rows, key=lambda r: r.modal_price)
            avg_demand = round(
                sum(r.demand_index for r in market_rows) / len(market_rows), 1
            )
            comparisons.append(
                {
                    "crop_name": crop_name,
                    "average_price": avg_modal,
                    "min_market_price": lowest_market.modal_price,
                    "max_market_price": best_market.modal_price,
                    "best_market": best_market.market_name,
                    "best_district": best_market.district,
                    "demand_index": avg_demand,
                    "unit": market_rows[0].unit,
                    "is_simulated": True,
                }
            )
        return comparisons

    @staticmethod
    def get_historical_series(crop_name: str = "Tomato"):
        rows = (
            MarketPriceHistory.query.filter(
                MarketPriceHistory.crop_name.ilike(crop_name)
            )
            .order_by(MarketPriceHistory.recorded_date.asc())
            .all()
        )
        by_date = defaultdict(list)
        for row in rows:
            by_date[row.recorded_date].append(row)

        series = []
        for date_str in sorted(by_date.keys()):
            day_rows = by_date[date_str]
            avg_modal = round(
                sum(r.modal_price for r in day_rows) / len(day_rows), 2
            )
            avg_min = round(sum(r.min_price for r in day_rows) / len(day_rows), 2)
            avg_max = round(sum(r.max_price for r in day_rows) / len(day_rows), 2)
            avg_demand = round(
                sum(r.demand_index for r in day_rows) / len(day_rows), 1
            )
            series.append(
                {
                    "date": date_str,
                    "modal_price": avg_modal,
                    "min_price": avg_min,
                    "max_price": avg_max,
                    "demand_index": avg_demand,
                }
            )
        return series

    @staticmethod
    def get_market_wise_table(crop_name: str = None, district: str = None):
        query = MarketPriceHistory.query
        if crop_name:
            query = query.filter(MarketPriceHistory.crop_name.ilike(crop_name))
        if district:
            query = query.filter(MarketPriceHistory.district.ilike(f"%{district}%"))

        rows = query.order_by(
            MarketPriceHistory.recorded_date.desc(), MarketPriceHistory.modal_price.desc()
        ).all()

        seen = set()
        latest = []
        for row in rows:
            key = (row.crop_name, row.market_name)
            if key not in seen:
                seen.add(key)
                latest.append(row.to_dict())
        return latest

    @staticmethod
    def get_platform_listing_highlights():
        open_listings = ProductListing.query.filter_by(status="open").all()
        if not open_listings:
            return []
        by_crop = defaultdict(list)
        for item in open_listings:
            by_crop[item.crop_name].append(item)

        highlights = []
        for crop, items in sorted(by_crop.items()):
            highest = max(
                (i.current_highest_bid or i.min_price for i in items), default=0
            )
            highlights.append(
                {
                    "crop_name": crop,
                    "active_listings": len(items),
                    "total_bids": sum(i.bid_count for i in items),
                    "top_live_price": highest,
                    "unit": items[0].unit,
                }
            )
        return highlights
