from app.routes.auth import auth_bp
from app.routes.farmers import farmers_bp
from app.routes.buyers import buyers_bp
from app.routes.products import products_bp
from app.routes.bidding import bidding_bp
from app.routes.transactions import transactions_bp
from app.routes.wallet import wallet_bp
from app.routes.rewards import rewards_bp
from app.routes.marketplace import marketplace_bp
from app.routes.intelligence import intelligence_bp
from app.routes.assistant import assistant_bp
from app.routes.admin import admin_bp

__all__ = [
    "auth_bp",
    "farmers_bp",
    "buyers_bp",
    "products_bp",
    "bidding_bp",
    "transactions_bp",
    "wallet_bp",
    "rewards_bp",
    "marketplace_bp",
    "intelligence_bp",
    "assistant_bp",
    "admin_bp",
]
