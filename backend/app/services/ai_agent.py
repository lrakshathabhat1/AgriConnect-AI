import requests
from flask import current_app
from app.models.product import ProductListing
from app.models.bid import Bid
from app.models.transaction import Transaction
from app.models.equipment import Equipment
from app.models.user import User
from app.services.market_analysis import MarketDataProvider
from app.services.demand_forecasting import forecast_crop_price
from app.services.recommendation import recommend_markets
from app.services.reward_engine import get_or_create_reward_account


SUPPORTED_MARKET_CROPS = [
    "Tomato",
    "Onion",
    "Rice",
    "Wheat",
    "Cotton",
    "Sugarcane",
    "Maize",
    "Potato",
    "Groundnut",
    "Chilli",
]

UNSUPPORTED_KNOWN_CROPS = ["Arecanut", "Coconut", "Ragi", "Banana", "Coffee", "Pepper", "Turmeric"]

CROP_ALIASES = {
    # Supported crops (EN, KN, HI, TA, TE, MR)
    "tomato": "Tomato",
    "tomatoes": "Tomato",
    "tamatar": "Tomato",
    "टमाटर": "Tomato",
    "ಟೊಮ್ಯಾಟೊ": "Tomato",
    "ಟೊಮೆಟೊ": "Tomato",
    "தக்காளி": "Tomato",
    "టమోటా": "Tomato",
    "onion": "Onion",
    "onions": "Onion",
    "pyaz": "Onion",
    "प्याज": "Onion",
    "ಈರುಳ್ಳಿ": "Onion",
    "कांदा": "Onion",
    "வெங்காயம்": "Onion",
    "ఉల్లిపాయ": "Onion",
    "rice": "Rice",
    "paddy": "Rice",
    "sona masoori": "Rice",
    "chawal": "Rice",
    "चावल": "Rice",
    "धान": "Rice",
    "ಅಕ್ಕಿ": "Rice",
    "ಭತ್ತ": "Rice",
    "அரிசி": "Rice",
    "బియ్యం": "Rice",
    "wheat": "Wheat",
    "gehun": "Wheat",
    "गेहूं": "Wheat",
    "ಗೋಧಿ": "Wheat",
    "கோதுமை": "Wheat",
    "గోధుమ": "Wheat",
    "cotton": "Cotton",
    "kapas": "Cotton",
    "कपास": "Cotton",
    "ಹತ್ತಿ": "Cotton",
    "பருத்தி": "Cotton",
    "పత్తి": "Cotton",
    "sugarcane": "Sugarcane",
    "ganna": "Sugarcane",
    "गन्ना": "Sugarcane",
    "ಕಬ್ಬು": "Sugarcane",
    "ऊस": "Sugarcane",
    "maize": "Maize",
    "corn": "Maize",
    "makka": "Maize",
    "मक्का": "Maize",
    "ಮೆಕ್ಕೆಜೋಳ": "Maize",
    "ಜೋಳ": "Maize",
    "potato": "Potato",
    "potatoes": "Potato",
    "aloo": "Potato",
    "आलू": "Potato",
    "ಆಲೂಗಡ್ಡೆ": "Potato",
    "ಬಟಾಟೆ": "Potato",
    "groundnut": "Groundnut",
    "peanut": "Groundnut",
    "moongfali": "Groundnut",
    "मूंगफली": "Groundnut",
    "ಶೇಂಗಾ": "Groundnut",
    "ಕಡಲೆಕಾಯಿ": "Groundnut",
    "chilli": "Chilli",
    "chillies": "Chilli",
    "byadgi": "Chilli",
    "mirch": "Chilli",
    "मिर्च": "Chilli",
    "ಮೆಣಸಿನಕಾಯಿ": "Chilli",
    # Known crops without seeded market history (never fabricate prices)
    "arecanut": "Arecanut",
    "areca": "Arecanut",
    "betelnut": "Arecanut",
    "supari": "Arecanut",
    "सुपारी": "Arecanut",
    "ಅಡಿಕೆ": "Arecanut",
    "ಅಡಿಕೆಯ": "Arecanut",
    "coconut": "Coconut",
    "nariyal": "Coconut",
    "नारियल": "Coconut",
    "ತೆಂಗು": "Coconut",
    "ತೆಂಗಿನಕಾಯಿ": "Coconut",
    "ragi": "Ragi",
    "finger millet": "Ragi",
    "रागी": "Ragi",
    "ರಾಗಿ": "Ragi",
    "banana": "Banana",
    "kela": "Banana",
    "ಬಾಳೆ": "Banana",
    "coffee": "Coffee",
    "ಕಾಫಿ": "Coffee",
    "pepper": "Pepper",
    "ಕಾಳುಮೆಣಸು": "Pepper",
    "turmeric": "Turmeric",
    "ಅರಿಶಿನ": "Turmeric",
    "हल्दी": "Turmeric",
}

CROP_DISPLAY = {
    "en": {
        "Tomato": "Tomato",
        "Onion": "Onion",
        "Rice": "Rice",
        "Wheat": "Wheat",
        "Cotton": "Cotton",
        "Sugarcane": "Sugarcane",
        "Maize": "Maize",
        "Potato": "Potato",
        "Groundnut": "Groundnut",
        "Chilli": "Chilli",
        "Arecanut": "Arecanut",
        "Coconut": "Coconut",
        "Ragi": "Ragi",
        "Banana": "Banana",
        "Coffee": "Coffee",
        "Pepper": "Pepper",
        "Turmeric": "Turmeric",
    },
    "kn": {
        "Tomato": "ಟೊಮ್ಯಾಟೊ (Tomato)",
        "Onion": "ಈರುಳ್ಳಿ (Onion)",
        "Rice": "ಅಕ್ಕಿ/ಭತ್ತ (Rice)",
        "Wheat": "ಗೋಧಿ (Wheat)",
        "Cotton": "ಹತ್ತಿ (Cotton)",
        "Sugarcane": "ಕಬ್ಬು (Sugarcane)",
        "Maize": "ಮೆಕ್ಕೆಜೋಳ (Maize)",
        "Potato": "ಆಲೂಗಡ್ಡೆ (Potato)",
        "Groundnut": "ಶೇಂಗಾ (Groundnut)",
        "Chilli": "ಮೆಣಸಿನಕಾಯಿ (Chilli)",
        "Arecanut": "ಅಡಿಕೆ (Arecanut)",
        "Coconut": "ತೆಂಗಿನಕಾಯಿ (Coconut)",
        "Ragi": "ರಾಗಿ (Ragi)",
        "Banana": "ಬಾಳೆಹಣ್ಣು (Banana)",
        "Coffee": "ಕಾಫಿ (Coffee)",
        "Pepper": "ಕಾಳುಮೆಣಸು (Pepper)",
        "Turmeric": "ಅರಿಶಿನ (Turmeric)",
    },
    "hi": {
        "Tomato": "टमाटर (Tomato)",
        "Onion": "प्याज (Onion)",
        "Rice": "चावल/धान (Rice)",
        "Wheat": "गेहूं (Wheat)",
        "Cotton": "कपास (Cotton)",
        "Sugarcane": "गन्ना (Sugarcane)",
        "Maize": "मक्का (Maize)",
        "Potato": "आलू (Potato)",
        "Groundnut": "मूंगफली (Groundnut)",
        "Chilli": "मिर्च (Chilli)",
        "Arecanut": "सुपारी (Arecanut)",
        "Coconut": "नारियल (Coconut)",
        "Ragi": "रागी (Ragi)",
        "Banana": "केला (Banana)",
        "Coffee": "कॉफी (Coffee)",
        "Pepper": "काली मिर्च (Pepper)",
        "Turmeric": "हल्दी (Turmeric)",
    },
}

SUGGESTIONS_BY_LANG = {
    "en": [
        "What is the current market price of tomatoes?",
        "Which market offers a better price for rice?",
        "Should I sell my onions now?",
        "What is the highest bid for my crop?",
        "How many reward points do I have?",
        "Show my recent transactions",
    ],
    "kn": [
        "ಈಗ ಸದ್ಯದಲ್ಲಿ ಯಾವ ಬೆಳೆಗೆ ಉತ್ತಮ ವ್ಯಾಪಾರ ಮಾಡುವ?",
        "ಈಗಿನ ಸಮಯದಲ್ಲಿ ಅಡಿಕೆಯ ಬೆಲೆಯನ್ನು ತಿಳಿಸಿ",
        "ಟೊಮ್ಯಾಟೊ ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಎಷ್ಟು?",
        "ನನ್ನ ಬೆಳೆಗಳಿಗೆ ಎಷ್ಟು ಬಿಡ್ ಬಂದಿದೆ?",
        "ನನ್ನ ರಿವಾರ್ಡ್ ಪಾಯಿಂಟ್ಸ್ ಎಷ್ಟು?",
        "ಯಾವ ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಉತ್ತಮ ಬೆಲೆ ಸಿಗುತ್ತದೆ?",
    ],
    "hi": [
        "टमाटर का वर्तमान बाज़ार भाव क्या है?",
        "चावल के लिए कौन सी मंडी बेहतर कीमत देती है?",
        "क्या मुझे अभी प्याज बेचना चाहिए?",
        "मेरी फसल पर सबसे ऊँची बोली कितनी है?",
        "मेरे पास कितने रिवॉर्ड अंक हैं?",
        "मेरे हाल के लेन-देन दिखाएं",
    ],
}

INTENT_KEYWORDS = {
    "reward_points": [
        "reward", "point", "points", "loyalty", "credit points",
        "ರಿವಾರ್ಡ್", "ಪಾಯಿಂಟ್", "ಪಾಯಿಂಟ್ಸ್", "ಬಹುಮಾನ", "ಅಂಕ",
        "रिवॉर्ड", "अंक", "पॉइंट", "पॉइंट्स", "इनाम",
    ],
    "equipment_discounts": [
        "equipment discount", "equipment discounts", "discount", "discounts", "redeem", "sponsor", "offer", "offers", "subsidy", "coupon",
        "ರಿಯಾಯಿತಿ", "ಡಿಸ್ಕೌಂಟ್", "ಆಫರ್", "ರಿಡೀಮ್",
        "छूट", "डिस्काउंट", "ऑफ़र", "रिडीम",
    ],
    "equipment_marketplace": [
        "equipment", "tractor", "seed", "seeds", "fertilizer", "sprayer", "irrigation", "tool", "tools", "moisture meter",
        "ಉಪಕರಣ", "ಬೀಜ", "ಗೊಬ್ಬರ", "ಟ್ರ್ಯಾಕ್ಟರ್", "ಸ್ಪ್ರೇಯರ್", "ನೀರಾವರಿ",
        "उपकरण", "बीज", "खाद", "उर्वरक", "ट्रैक्टर", "सिंचाई", "स्प्रेयर",
    ],
    "transaction_settlement": [
        "settle", "settlement", "receipt", "pay for", "how to pay", "payment status", "refund",
        "ರಸೀದಿ", "ಪಾವತಿ ಹೇಗೆ", "ಸೆಟಲ್",
        "रसीद", "भुगतान कैसे", "रिफंड",
    ],
    "transaction_history": [
        "transaction", "transactions", "sales history", "purchase history", "completed deal", "my deals", "my orders",
        "ವಹಿವಾಟು", "ವಹಿವಾಟುಗಳು", "ಮಾರಾಟದ ಇತಿಹಾಸ",
        "लेन-देन", "लेनदेन", "सौदे", "बिक्री इतिहास",
    ],
    "buyer_wallet": [
        "wallet", "balance", "add funds", "top up", "prepaid",
        "ವ್ಯಾಲೆಟ್", "ಬಾಕಿ", "ಹಣ ಸೇರಿಸಿ",
        "वॉलेट", "बैलेंस", "शेष राशि", "फंड",
    ],
    "highest_bid": [
        "highest bid", "best bid", "top bid", "which buyer", "winning bid", "highest offer",
        "ಗರಿಷ್ಠ ಬಿಡ್", "ಅತಿ ಹೆಚ್ಚು ಬಿಡ್", "ಯಾವ ಖರೀದಿದಾರ",
        "सबसे ऊँची बोली", "सबसे बड़ी बोली", "किस खरीदार",
    ],
    "live_bids": [
        "how many bid", "received bid", "bids on my", "live bid", "active bid", "my bids", "bids",
        "ಎಷ್ಟು ಬಿಡ್", "ಬಿಡ್ ಬಂದಿದೆ", "ಬಿಡ್‌ಗಳು", "ಬಿಡ್ಡಿಂಗ್",
        "कितनी बोली", "बोलियाँ", "बोली",
    ],
    "farmer_listings": [
        "my listing", "my listings", "my crop", "my crops", "show my produce", "active listing",
        "ನನ್ನ ಬೆಳೆಗಳು", "ನನ್ನ ಪಟ್ಟಿ", "ನನ್ನ ಬೆಳೆ",
        "मेरी फसलें", "मेरी सूची", "मेरी लिस्टिंग",
    ],
    "listing_instructions": [
        "how do i list", "how to list", "list my produce", "create listing", "how bidding works", "how it works", "steps to sell",
        "ಹೇಗೆ ಸೇರಿಸಬೇಕು", "ಪಟ್ಟಿ ಮಾಡುವುದು ಹೇಗೆ", "ಬಿಡ್ಡಿಂಗ್ ಹೇಗೆ",
        "कैसे सूचीबद्ध", "फसल कैसे बेचें", "प्रक्रिया",
    ],
    "market_comparison": [
        "which market", "better price", "compare market", "best mandi", "best market", "where to sell",
        "ಯಾವ ಮಾರುಕಟ್ಟೆ", "ಉತ್ತಮ ಬೆಲೆ ಸಿಗುತ್ತದೆ", "ಮಾರುಕಟ್ಟೆ ಹೋಲಿಕೆ",
        "कौन सी मंडी", "बेहतर कीमत", "किस मंडी", "बाज़ार तुलना",
    ],
    "selling_recommendation": [
        "should i sell", "when to sell", "good to sell", "best crop to trade", "profitable crop", "which crop", "sell now", "hold", "forecast", "demand", "what crop",
        "ಯಾವ ಬೆಳೆ", "ಉತ್ತಮ ವ್ಯಾಪಾರ", "ವ್ಯಾಪಾರ ಮಾಡುವ", "ಮಾರಾಟ ಮಾಡಬಹುದಾ", "ಈಗ ಮಾರಬೇಕಾ", "ಲಾಭದಾಯಕ",
        "कौन सी फसल", "अभी बेचना", "मुनाफा", "अच्छा व्यापार", "बेचूं", "मांग",
    ],
    "crop_price": [
        "price", "prices", "rate", "rates", "cost", "value", "mandi price", "market price",
        "ಬೆಲೆ", "ದರ", "ಮಾರುಕಟ್ಟೆ ದರ", "ಬೆಳೆಯನ್ನು",
        "भाव", "कीमत", "दाम", "रेट",
    ],
    "general_agriculture": [
        "soil", "irrigation", "moisture", "harvest", "organic", "pest", "storage", "kharif", "rabi", "fertilizer schedule", "farming tip",
        "ಮಣ್ಣು", "ಕೃಷಿ", "ಕೊಯ್ಲು", "ಕೀಟ", "ಸಾವಯವ", "ಸಲಹೆ",
        "मिट्टी", "खेती", "कटाई", "जैविक", "कीट", "भंडारण",
    ],
    "greeting": [
        "hello", "hi", "hey", "namaste", "good morning", "good evening",
        "ನಮಸ್ಕಾರ", "ಹಲೋ", "ಹಾಯ್",
        "नमस्ते", "नमस्कार", "हेलो",
    ],
}


def _crop_label(crop_name: str, language: str) -> str:
    lang_map = CROP_DISPLAY.get(language) or CROP_DISPLAY["en"]
    return lang_map.get(crop_name, crop_name)


def _detect_crop(text: str):
    lowered = (text or "").lower()
    for alias, canonical in sorted(CROP_ALIASES.items(), key=lambda kv: len(kv[0]), reverse=True):
        if alias in lowered:
            return canonical
    for crop in SUPPORTED_MARKET_CROPS + UNSUPPORTED_KNOWN_CROPS:
        if crop.lower() in lowered:
            return crop
    return None


def _classify_intent(text: str, crop: str = None) -> str:
    lowered = (text or "").strip().lower()
    if not lowered:
        return "unclear"

    # Score intents by matched keywords (longest phrases weighted higher)
    scores = {}
    for intent, phrases in INTENT_KEYWORDS.items():
        score = 0
        for phrase in phrases:
            if phrase in lowered:
                score += max(1, len(phrase.split()))
        if score > 0:
            scores[intent] = score

    # Pure short greeting check
    if scores.get("greeting") and len(scores) == 1 and len(lowered.split()) <= 4:
        return "greeting"
    scores.pop("greeting", None)

    # Disambiguate farmer listings vs highest bid when both words appear
    if "highest_bid" in scores and "farmer_listings" in scores:
        if any(w in lowered for w in ["highest", "best", "top", "which buyer", "ಗರಿಷ್ಠ", "सबसे ऊँची"]):
            scores["highest_bid"] += 2

    if scores:
        best_intent = max(scores.items(), key=lambda kv: kv[1])[0]
        return best_intent

    # If a crop was explicitly named (e.g. "Arecanut?" or "Tomato?") treat as crop_price
    if crop:
        return "crop_price"

    return "unclear"


def _build_user_context(user: User):
    if not user:
        return {"role": "guest", "name": "Guest"}

    ctx = {
        "user_id": user.id,
        "name": user.name,
        "role": user.role,
        "preferred_language": user.preferred_language,
    }

    if user.role == "farmer":
        fp = user.farmer_profile
        listings = (
            ProductListing.query.filter_by(farmer_id=user.id)
            .order_by(ProductListing.created_at.desc())
            .all()
        )
        reward = get_or_create_reward_account(user.id)
        txns = (
            Transaction.query.filter_by(farmer_id=user.id)
            .order_by(Transaction.created_at.desc())
            .all()
        )
        listing_summaries = []
        for l in listings:
            top_bid = (
                Bid.query.filter(
                    Bid.listing_id == l.id,
                    Bid.status.in_(["active", "outbid", "accepted"]),
                )
                .order_by(Bid.amount.desc())
                .first()
            )
            listing_summaries.append(
                {
                    "id": l.id,
                    "crop_name": l.crop_name,
                    "status": l.status,
                    "quantity": l.quantity,
                    "unit": l.unit,
                    "min_price": l.min_price,
                    "current_highest_bid": l.current_highest_bid,
                    "bid_count": l.bid_count,
                    "top_buyer": (
                        top_bid.buyer.buyer_profile.business_name
                        if top_bid and top_bid.buyer and top_bid.buyer.buyer_profile
                        else (top_bid.buyer.name if top_bid and top_bid.buyer else None)
                    ),
                }
            )
        ctx["district"] = fp.district if fp else "Karnataka"
        ctx["state"] = fp.state if fp else "Karnataka"
        ctx["reward_points"] = reward.available_points
        ctx["total_earned_points"] = reward.total_earned
        ctx["listings"] = listing_summaries
        ctx["transactions"] = [t.to_dict() for t in txns[:5]]
    elif user.role == "buyer":
        bp = user.buyer_profile
        wallet_balance = user.wallet.balance if user.wallet else 0.0
        bids = (
            Bid.query.filter_by(buyer_id=user.id)
            .order_by(Bid.created_at.desc())
            .all()
        )
        txns = (
            Transaction.query.filter_by(buyer_id=user.id)
            .order_by(Transaction.created_at.desc())
            .all()
        )
        ctx["business_name"] = bp.business_name if bp else user.name
        ctx["location"] = bp.location if bp else ""
        ctx["district"] = bp.district if bp else None
        ctx["wallet_balance"] = round(wallet_balance, 2)
        ctx["active_bids"] = sum(1 for b in bids if b.status in {"active", "outbid"})
        ctx["transactions"] = [t.to_dict() for t in txns[:5]]
    elif user.role == "admin":
        ctx["total_listings"] = ProductListing.query.count()
        ctx["total_transactions"] = Transaction.query.count()
        ctx["transactions"] = [
            t.to_dict()
            for t in Transaction.query.order_by(Transaction.created_at.desc()).limit(5).all()
        ]

    return ctx


def _reply_unsupported_crop(crop: str, language: str):
    label = _crop_label(crop, language)
    supported = ", ".join(_crop_label(c, language) for c in SUPPORTED_MARKET_CROPS[:6])
    if language == "kn":
        return (
            f"**{label}** ಬೆಳೆಗೆ ಪ್ರಸ್ತುತ ನಮ್ಮ ಡೇಟಾಬೇಸ್‌ನಲ್ಲಿ ಪರಿಶೀಲಿಸಿದ ಅಥವಾ ಮಾದರಿ ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ದಾಖಲೆ ಲಭ್ಯವಿಲ್ಲ.\n"
            f"ನಾವು ಸುಳ್ಳು ಅಥವಾ ಊಹಿಸಿದ ಬೆಲೆಗಳನ್ನು ನೀಡುವುದಿಲ್ಲ. ಪ್ರಸ್ತುತ ಮಾದರಿ ಬೆಲೆ ವಿಶ್ಲೇಷಣೆ ಈ ಬೆಳೆಗಳಿಗೆ ಲಭ್ಯವಿದೆ: {supported}.\n"
            f"ನೀವು ನಿಮ್ಮ {label} ಬೆಳೆಯನ್ನು ನೇರವಾಗಿ ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಪಟ್ಟಿ ಮಾಡಿ ಖರೀದಿದಾರರಿಂದ ಲೈವ್ ಬಿಡ್ ಪಡೆಯಬಹುದು."
        )
    if language == "hi":
        return (
            f"क्षमा करें, **{label}** के लिए अभी हमारे डेटाबेस में कोई सत्यापित या नमूना बाज़ार मूल्य रिकॉर्ड उपलब्ध नहीं है।\n"
            f"हम अनुमानित या नकली भाव नहीं दिखाते। वर्तमान में नमूना मूल्य जानकारी इन फसलों के लिए उपलब्ध है: {supported}।\n"
            f"आप फिर भी अपनी {label} फसल को सीधे बाज़ार में सूचीबद्ध करके खरीदारों से लाइव बोली प्राप्त कर सकते हैं।"
        )
    return (
        f"I do not currently have a verified or sample market price record for **{label}** in AgriConnect AI's database.\n"
        f"Rather than estimating unverified prices, sample market intelligence is currently available for: {', '.join(SUPPORTED_MARKET_CROPS)}.\n"
        f"You can still list your {label} harvest directly on the Marketplace to discover real buyer offers through live bidding."
    )


def _local_rule_based_reply(query: str, user: User, language: str = "en"):
    q = (query or "").strip()
    crop = _detect_crop(q)
    intent = _classify_intent(q, crop)
    ctx = _build_user_context(user)
    suggestions = SUGGESTIONS_BY_LANG.get(language, SUGGESTIONS_BY_LANG["en"])

    # Unsupported / unseeded crop explicitly requested
    if crop and crop not in SUPPORTED_MARKET_CROPS and intent in {"crop_price", "market_comparison", "selling_recommendation"}:
        reply = _reply_unsupported_crop(crop, language)
        return _format_response(reply, language, "local_rule_based", suggestions, ctx, intent)

    # 1. Reward points
    if intent == "reward_points":
        if user and user.role == "farmer":
            pts = ctx.get("reward_points", 0)
            earned = ctx.get("total_earned_points", pts)
            if language == "kn":
                reply = (
                    f"ನಿಮ್ಮ ಖಾತೆಯಲ್ಲಿ ಪ್ರಸ್ತುತ **{pts} AgriConnect ಲಾಯಲ್ಟಿ ಪಾಯಿಂಟ್ಸ್** ಲಭ್ಯವಿದೆ (ಒಟ್ಟು ಗಳಿಸಿದ್ದು: {earned} ಪಾಯಿಂಟ್ಸ್). "
                    f"1 ಪಾಯಿಂಟ್ = ₹1 ರಿಯಾಯಿತಿ (ಉಪಕರಣ ಮಳಿಗೆಯಲ್ಲಿ ಅರ್ಹ ಉತ್ಪನ್ನಗಳಿಗೆ). "
                    f"ಪ್ರೊಫೈಲ್ ಪೂರ್ಣಗೊಳಿಸಲು +50, ಬೆಳೆ ಪಟ್ಟಿಗೆ +10 ಮತ್ತು ಯಶಸ್ವಿ ವಹಿವಾಟಿಗೆ +100 ಪಾಯಿಂಟ್ಸ್ ಸಿಗುತ್ತವೆ."
                )
            elif language == "hi":
                reply = (
                    f"आपके खाते में अभी **{pts} AgriConnect लॉयल्टी पॉइंट्स** उपलब्ध हैं (कुल अर्जित: {earned} पॉइंट्स)। "
                    f"1 पॉइंट = उपकरण स्टोर में पात्र उत्पादों पर ₹1 की छूट। "
                    f"प्रोफ़ाइल पूरा करने पर +50, फसल लिस्टिंग पर +10 और सफल सौदे पर +100 अंक मिलते हैं।"
                )
            else:
                reply = (
                    f"You currently have **{pts} available AgriConnect loyalty points** (total earned: {earned} pts; 1 point = ₹1 discount on eligible equipment). "
                    f"Points are loyalty credits (not loans) earned via profile completion (+50), crop listings (+10), and accepted trades (+100)."
                )
        else:
            if language == "kn":
                reply = "ರೈತರು ಪ್ರೊಫೈಲ್ ಪೂರ್ಣಗೊಳಿಸಲು (+50), ಬೆಳೆ ಪಟ್ಟಿಗೆ (+10) ಮತ್ತು ವ್ಯಾಪಾರ ಪೂರ್ಣಗೊಳಿಸಲು (+100) ಲಾಯಲ್ಟಿ ಪಾಯಿಂಟ್ಸ್ ಗಳಿಸುತ್ತಾರೆ."
            elif language == "hi":
                reply = "किसान प्रोफ़ाइल (+50), फसल लिस्टिंग (+10) और पूर्ण व्यापार (+100) पर लॉयल्टी अंक अर्जित करते हैं।"
            else:
                reply = (
                    "Farmers earn loyalty reward points automatically (+50 profile, +10 per crop listing, +100 per accepted trade) "
                    "which can be redeemed for discounts in the Agricultural Equipment Marketplace."
                )
        return _format_response(reply, language, "local_rule_based", suggestions, ctx, intent)

    # 2. Highest bid / Live bids
    if intent in {"highest_bid", "live_bids"}:
        if user and user.role == "farmer":
            listings = ctx.get("listings", [])
            if not listings:
                if language == "kn":
                    reply = "ನೀವು ಇನ್ನೂ ಯಾವುದೇ ಬೆಳೆ ಪಟ್ಟಿಯನ್ನು ಪ್ರಕಟಿಸಿಲ್ಲ. 'ಬೆಳೆ ಸೇರಿಸಿ' ಪುಟಕ್ಕೆ ಹೋಗಿ ಬೆಳೆ, ಪ್ರಮಾಣ ಮತ್ತು ಕನಿಷ್ಠ ಬೆಲೆ ನಮೂದಿಸಿ."
                elif language == "hi":
                    reply = "आपने अभी तक कोई फसल सूचीबद्ध नहीं की है। 'फसल सूचीबद्ध करें' पर जाकर मात्रा और न्यूनतम कीमत दर्ज करें।"
                else:
                    reply = "You have not published any crop listings yet. Open **Create Listing** to publish your harvest and start receiving bids."
            else:
                target = None
                if crop:
                    target = next((l for l in listings if l["crop_name"].lower() == crop.lower()), None)
                if not target:
                    target = max(listings, key=lambda x: (x["current_highest_bid"], x["bid_count"]))
                total_bids_all = sum(l["bid_count"] for l in listings)
                crop_lbl = _crop_label(target["crop_name"], language)
                if target["bid_count"] > 0:
                    buyer_txt = target.get("top_buyer") or "Verified Buyer"
                    if language == "kn":
                        reply = (
                            f"ನಿಮ್ಮ **{crop_lbl}** ಪಟ್ಟಿಗೆ ({target['quantity']} {target['unit']}, ಸ್ಥಿತಿ: {target['status']}) "
                            f"ಒಟ್ಟು **{target['bid_count']} ಬಿಡ್** ಬಂದಿವೆ (ನಿಮ್ಮ ಎಲ್ಲಾ ಪಟ್ಟಿಗಳಲ್ಲಿ ಒಟ್ಟು {total_bids_all} ಬಿಡ್‌ಗಳು). "
                            f"ಗರಿಷ್ಠ ಬಿಡ್ **₹{target['current_highest_bid']}/{target['unit']}** (**{buyer_txt}** ಅವರಿಂದ). "
                            f"ನಿಮ್ಮ ಕನಿಷ್ಠ ಬೆಲೆ ₹{target['min_price']}/{target['unit']}. ಬಿಡ್ ಸ್ವೀಕರಿಸುವ ಅಂತಿಮ ನಿರ್ಧಾರ ನಿಮ್ಮದೇ."
                        )
                    elif language == "hi":
                        reply = (
                            f"आपकी **{crop_lbl}** लिस्टिंग ({target['quantity']} {target['unit']}, स्थिति: {target['status']}) पर "
                            f"**{target['bid_count']} बोलियाँ** आई हैं (कुल सभी फसलों पर {total_bids_all} बोलियाँ)। "
                            f"सबसे ऊँची बोली **₹{target['current_highest_bid']}/{target['unit']}** (**{buyer_txt}**) की है। "
                            f"आपका न्यूनतम मूल्य ₹{target['min_price']}/{target['unit']} था।"
                        )
                    else:
                        reply = (
                            f"Your **{target['crop_name']}** listing ({target['quantity']} {target['unit']}, status: {target['status']}) "
                            f"has **{target['bid_count']} bid(s)** (total across your listings: {total_bids_all}). "
                            f"The highest bid is **₹{target['current_highest_bid']}/{target['unit']}** by **{buyer_txt}** "
                            f"(your min price: ₹{target['min_price']}/{target['unit']}). You choose whether to accept."
                        )
                else:
                    if language == "kn":
                        reply = (
                            f"ನಿಮ್ಮ **{crop_lbl}** ಪಟ್ಟಿಗೆ (ಕನಿಷ್ಠ ಬೆಲೆ ₹{target['min_price']}/{target['unit']}) ಇನ್ನೂ 0 ಬಿಡ್ ಬಂದಿವೆ. "
                            f"ಖರೀದಿದಾರರು ಬಿಡ್ ಮಾಡಿದ ತಕ್ಷಣ ನಿಮಗೆ ಸೂಚನೆ ಸಿಗುತ್ತದೆ."
                        )
                    elif language == "hi":
                        reply = (
                            f"आपकी **{crop_lbl}** लिस्टिंग (न्यूनतम मूल्य ₹{target['min_price']}/{target['unit']}) पर अभी 0 बोलियाँ हैं।"
                        )
                    else:
                        reply = (
                            f"Your **{target['crop_name']}** listing (min price ₹{target['min_price']}/{target['unit']}) currently has **0 bids**. "
                            f"You will be notified immediately when verified buyers place bids."
                        )
        elif user and user.role == "buyer":
            active_b = ctx.get("active_bids", 0)
            if language == "kn":
                reply = f"ನಿಮ್ಮ ಖಾತೆಯಲ್ಲಿ ಪ್ರಸ್ತುತ **{active_b}** ಸಕ್ರಿಯ ಬಿಡ್‌ಗಳು ಇವೆ. ಲೈವ್ ಬಿಡ್ಡಿಂಗ್ ರೂಮ್‌ನಲ್ಲಿ ಇತರ ಖರೀದಿದಾರರ ಬಿಡ್‌ಗಳನ್ನು ಪರಿಶೀಲಿಸಬಹುದು."
            elif language == "hi":
                reply = f"आपके खरीदार खाते में अभी **{active_b}** सक्रिय बोलियाँ हैं।"
            else:
                reply = f"You currently have **{active_b}** active/competing bid(s). Visit your **Buyer Dashboard** or open any Marketplace lot's **Bid Room**."
        else:
            open_top = (
                ProductListing.query.filter_by(status="open")
                .order_by(ProductListing.current_highest_bid.desc())
                .first()
            )
            if open_top:
                crop_lbl = _crop_label(open_top.crop_name, language)
                if language == "kn":
                    reply = f"ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಪ್ರಸ್ತುತ ಗರಿಷ್ಠ ಬಿಡ್ **{crop_lbl}** ಬೆಳೆಗೆ **₹{open_top.current_highest_bid}/{open_top.unit}** ({open_top.district}, {open_top.bid_count} ಬಿಡ್‌ಗಳು)."
                elif language == "hi":
                    reply = f"बाज़ार में अभी सबसे ऊँची बोली **{crop_lbl}** पर **₹{open_top.current_highest_bid}/{open_top.unit}** ({open_top.district}, {open_top.bid_count} बोलियाँ) है।"
                else:
                    reply = f"The top active bid on the marketplace right now is **₹{open_top.current_highest_bid}/{open_top.unit}** for **{open_top.crop_name}** in {open_top.district} ({open_top.bid_count} bids)."
            else:
                reply = "There are currently no open listings with active bids."
        return _format_response(reply, language, "local_rule_based", suggestions, ctx, intent)

    # 3. Farmer crop listings
    if intent == "farmer_listings":
        if user and user.role == "farmer":
            listings = ctx.get("listings", [])
            if not listings:
                reply = (
                    "ನೀವು ಇನ್ನೂ ಯಾವುದೇ ಬೆಳೆ ಪಟ್ಟಿ ಮಾಡಿಲ್ಲ." if language == "kn"
                    else ("आपने अभी कोई फसल सूचीबद्ध नहीं की है।" if language == "hi" else "You have 0 crop listings right now. Go to **Create Listing** to add your harvest.")
                )
            else:
                lines = [
                    f"• {l['crop_name']} ({l['quantity']} {l['unit']}) — {l['status']} | Min ₹{l['min_price']} | Top Bid ₹{l['current_highest_bid']} ({l['bid_count']} bids)"
                    for l in listings[:5]
                ]
                header = (
                    f"ನಿಮ್ಮ **{len(listings)} ಬೆಳೆ ಪಟ್ಟಿಗಳು**:" if language == "kn"
                    else (f"आपकी **{len(listings)} फसल लिस्टिंग**:" if language == "hi" else f"Your **{len(listings)} crop listing(s)**:")
                )
                reply = header + "\n" + "\n".join(lines)
        else:
            open_count = ProductListing.query.filter_by(status="open").count()
            reply = (
                f"ಪ್ರಸ್ತುತ ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ **{open_count}** ಸಕ್ರಿಯ ಬೆಳೆ ಪಟ್ಟಿಗಳು ಲಭ್ಯವಿವೆ." if language == "kn"
                else (f"बाज़ार में अभी **{open_count}** सक्रिय फसल लिस्टिंग उपलब्ध हैं।" if language == "hi" else f"There are currently **{open_count}** open crop listings in the Marketplace.")
            )
        return _format_response(reply, language, "local_rule_based", suggestions, ctx, intent)

    # 4. Transaction history & settlement
    if intent in {"transaction_history", "transaction_settlement"}:
        txns = ctx.get("transactions", [])
        if user and txns:
            lines = [
                f"• {t['reference_code']}: {t['crop_name']} ({t['quantity']} {t['unit']}) — ₹{t['total_amount']:,.2f} [{t['payment_status']}]"
                for t in txns[:4]
            ]
            if language == "kn":
                reply = f"ನಿಮ್ಮ ಇತ್ತೀಚಿನ **{len(txns)} ವಹಿವಾಟುಗಳು**:\n" + "\n".join(lines) + "\nಪೂರ್ಣ ವಿವರ, PDF/Excel ವರದಿ ಮತ್ತು ಡಿಜಿಟಲ್ ರಸೀದಿಗಾಗಿ **ವಹಿವಾಟುಗಳು** ಪುಟವನ್ನು ತೆರೆಯಿರಿ."
            elif language == "hi":
                reply = f"आपके हाल के **{len(txns)} लेन-देन**:\n" + "\n".join(lines) + "\nरसीद और PDF/Excel रिपोर्ट के लिए **लेन-देन** पृष्ठ खोलें।"
            else:
                reply = f"Your recent **{len(txns)} transaction(s)**:\n" + "\n".join(lines) + "\nOpen the **Transactions** page for digital receipts, wallet settlement, and PDF/Excel reports."
        elif user:
            if language == "kn":
                reply = "ನಿಮ್ಮ ಖಾತೆಯಲ್ಲಿ ಇನ್ನೂ ಯಾವುದೇ ವಹಿವಾಟು ದಾಖಲಾಗಿಲ್ಲ. ರೈತರು ಬಿಡ್ ಸ್ವೀಕರಿಸಿದ ತಕ್ಷಣ ವಹಿವಾಟು ರಚನೆಯಾಗುತ್ತದೆ."
            elif language == "hi":
                reply = "आपके खाते में अभी कोई लेन-देन दर्ज नहीं है। किसान द्वारा बोली स्वीकार करते ही लेन-देन बनता है।"
            else:
                reply = "You have no transactions recorded yet. A transaction is created once a farmer accepts a buyer's bid."
        else:
            reply = "Please log in to view your authorized transaction history, digital receipts, and PDF/Excel reports."
        return _format_response(reply, language, "local_rule_based", suggestions, ctx, intent)

    # 5. Buyer Wallet
    if intent == "buyer_wallet":
        if user and user.role == "buyer":
            bal = ctx.get("wallet_balance", 0.0)
            if language == "kn":
                reply = f"ನಿಮ್ಮ ಸಿಮ್ಯುಲೇಟೆಡ್ ಖರೀದಿದಾರ ವ್ಯಾಲೆಟ್ ಬಾಕಿ **₹{bal:,.2f}**. ವ್ಯಾಲೆಟ್ ಪುಟದಲ್ಲಿ ಡೆಮೊ ಹಣ ಸೇರಿಸಿ ಒಪ್ಪಿಕೊಂಡ ಬಿಡ್‌ಗಳಿಗೆ ಪಾವತಿ ಮಾಡಬಹುದು."
            elif language == "hi":
                reply = f"आपका सिमुलेटेड खरीदार वॉलेट बैलेंस **₹{bal:,.2f}** है। आप वॉलेट पृष्ठ से डेमो फंड जोड़ सकते हैं।"
            else:
                reply = f"Your simulated buyer prepaid wallet balance is **₹{bal:,.2f}**. Add demo funds or settle accepted bids in the **Buyer Wallet** and **Transactions** pages."
        else:
            if language == "kn":
                reply = "ರೈತರಿಗೆ AgriConnect AI 100% ಉಚಿತವಾಗಿದೆ. ಖರೀದಿದಾರರು ಮಾತ್ರ ಪಾವತಿಗಾಗಿ ಪ್ರಿಪೇಯ್ಡ್ ಡೆಮೊ ವ್ಯಾಲೆಟ್ ಬಳಸುತ್ತಾರೆ."
            elif language == "hi":
                reply = "किसानों के लिए AgriConnect AI 100% मुफ़्त है। केवल खरीदार प्रीपेड डेमो वॉलेट का उपयोग करते हैं।"
            else:
                reply = "AgriConnect AI is **100% free for farmers**. Buyers use an optional prepaid sandbox wallet to settle accepted bids and generate digital receipts."
        return _format_response(reply, language, "local_rule_based", suggestions, ctx, intent)

    # 6. Equipment marketplace & discounts
    if intent in {"equipment_marketplace", "equipment_discounts"}:
        eq_count = Equipment.query.filter_by(is_active=True).count()
        top_offer = Equipment.query.filter_by(is_active=True).order_by(Equipment.discount_percent.desc()).first()
        offer_note = f"{top_offer.name} ({top_offer.discount_percent}% off)" if top_offer else "Seeds, Fertilizers, Irrigation & Tools"
        if language == "kn":
            reply = f"ಉಪಕರಣ ಮಳಿಗೆಯಲ್ಲಿ **{eq_count} ಕೃಷಿ ಉತ್ಪನ್ನಗಳು** ಲಭ್ಯವಿವೆ (ಉದಾ: {offer_note}). ರೈತರು ತಮ್ಮ ರಿವಾರ್ಡ್ ಪಾಯಿಂಟ್ಸ್ (1 ಪಾಯಿಂಟ್ = ₹1) ಬಳಸಿ ಹೆಚ್ಚುವರಿ ರಿಯಾಯಿತಿ ಪಡೆಯಬಹುದು."
        elif language == "hi":
            reply = f"उपकरण स्टोर में **{eq_count} कृषि उत्पाद** उपलब्ध हैं (जैसे: {offer_note})। किसान अपने रिवॉर्ड अंक (1 अंक = ₹1 छूट) रिडीम कर सकते हैं।"
        else:
            reply = f"The Equipment Store offers **{eq_count} agricultural products** across 7 categories (top demo offer: {offer_note}). Farmers can redeem loyalty points (1 pt = ₹1 off) at checkout."
        return _format_response(reply, language, "local_rule_based", suggestions, ctx, intent)

    # 7. Listing / Bidding instructions
    if intent == "listing_instructions":
        if language == "kn":
            reply = (
                "AgriConnect AI ನಲ್ಲಿ ಬೆಳೆ ಮಾರಾಟ ಮಾಡುವ ವಿಧಾನ:\n"
                "1. **ಬೆಳೆ ಸೇರಿಸಿ (ಉಚಿತ):** ಬೆಳೆ ಹೆಸರು, ಪ್ರಮಾಣ, ಗುಣಮಟ್ಟ ಮತ್ತು ಕನಿಷ್ಠ ಬೆಲೆ ನಮೂದಿಸಿ.\n"
                "2. **ಲೈವ್ ಬಿಡ್ಡಿಂಗ್:** ಪರಿಶೀಲಿಸಿದ ಖರೀದಿದಾರರು ಪೈಪೋಟಿಯ ಬಿಡ್‌ಗಳನ್ನು ಸಲ್ಲಿಸುತ್ತಾರೆ.\n"
                "3. **ರೈತರ ನಿರ್ಧಾರ:** ಉತ್ತಮ ಬಿಡ್ ಆಯ್ಕೆ ಮಾಡಿ **ಸ್ವೀಕರಿಸಿ** ಕ್ಲಿಕ್ ಮಾಡಿ (+100 ಪಾಯಿಂಟ್ಸ್ ಪಡೆಯಿರಿ)."
            )
        elif language == "hi":
            reply = (
                "AgriConnect AI पर फसल बेचने की प्रक्रिया:\n"
                "1. **फसल सूचीबद्ध करें (मुफ़्त):** फसल, मात्रा, गुणवत्ता और न्यूनतम मूल्य दर्ज करें।\n"
                "2. **लाइव बोली:** सत्यापित खरीदार प्रतिस्पर्धी बोलियाँ लगाते हैं।\n"
                "3. **किसान का निर्णय:** सबसे अच्छी बोली स्वीकार करें और +100 रिवॉर्ड अंक पाएं।"
            )
        else:
            reply = (
                "How direct trading works on AgriConnect AI:\n"
                "1. **Create Listing (Free):** Enter crop, quantity, quality grade, harvest date, and **minimum acceptable price**.\n"
                "2. **Live Bidding:** Verified buyers compete in real time via Socket.IO.\n"
                "3. **Farmer Decides:** Highest bids are never auto-accepted — click **Accept** on your chosen offer to close the deal and earn +100 points."
            )
        return _format_response(reply, language, "local_rule_based", suggestions, ctx, intent)

    # 8. Selling recommendation / best crop to trade right now (without a specific crop)
    if intent == "selling_recommendation" and not crop:
        comparisons = MarketDataProvider.get_crop_comparison()
        top_demand = sorted(comparisons, key=lambda c: (c["demand_index"], c["average_price"]), reverse=True)[:3]
        if top_demand:
            if language == "kn":
                items_txt = "\n".join(
                    f"• **{_crop_label(c['crop_name'], 'kn')}**: ಮಾದರಿ ಸರಾಸರಿ ಬೆಲೆ ₹{c['average_price']}/{c['unit']} | ಬೇಡಿಕೆ ಸೂಚ್ಯಂಕ: {c['demand_index']}/100 (ಉತ್ತಮ ಮಾರುಕಟ್ಟೆ: {c['best_district']})"
                    for c in top_demand
                )
                reply = (
                    f"ಪ್ರಸ್ತುತ **ಮಾದರಿ ಮಾರುಕಟ್ಟೆ ಡೇಟಾ** ಆಧಾರದ ಮೇಲೆ ಹೆಚ್ಚಿನ ಬೇಡಿಕೆ ಮತ್ತು ಉತ್ತಮ ವ್ಯಾಪಾರ ಅವಕಾಶವಿರುವ ಪ್ರಮುಖ ಬೆಳೆಗಳು:\n{items_txt}\n"
                    f"*(ಸೂಚನೆ: ಇದು ಪ್ರೊಟೊಟೈಪ್ ಡೆಮೊ ಡೇಟಾ; ನೇರ ಸರ್ಕಾರಿ APMC ದರವಲ್ಲ.)*"
                )
            elif language == "hi":
                items_txt = "\n".join(
                    f"• **{_crop_label(c['crop_name'], 'hi')}**: नमूना औसत भाव ₹{c['average_price']}/{c['unit']} | मांग सूचकांक: {c['demand_index']}/100 (शीर्ष मंडी: {c['best_district']})"
                    for c in top_demand
                )
                reply = (
                    f"वर्तमान **नमूना बाज़ार डेटा** के अनुसार उच्च मांग और बेहतर व्यापार वाली प्रमुख फसलें:\n{items_txt}\n"
                    f"*(नोट: यह प्रोटोटाइप डेमो डेटा है, लाइव सरकारी मंडी भाव नहीं।)*"
                )
            else:
                items_txt = "\n".join(
                    f"• **{c['crop_name']}**: Sample avg ₹{c['average_price']}/{c['unit']} | Demand Index: {c['demand_index']}/100 (Top district: {c['best_district']})"
                    for c in top_demand
                )
                reply = (
                    f"Based on our **sample market dataset**, the top crops by demand index and active buyer interest are:\n{items_txt}\n"
                    f"*(Note: Sample demonstration data, not live Agmarknet/eNAM prices.)*"
                )
        else:
            reply = "Sample market comparisons are available on the Market Intelligence dashboard."
        return _format_response(reply, language, "local_rule_based", suggestions, ctx, intent)

    # 9. Crop price / market comparison / crop-specific selling recommendation
    if crop or intent in {"crop_price", "market_comparison", "selling_recommendation"}:
        target_crop = crop or "Tomato"
        if target_crop not in SUPPORTED_MARKET_CROPS:
            reply = _reply_unsupported_crop(target_crop, language)
            return _format_response(reply, language, "local_rule_based", suggestions, ctx, intent)

        district = ctx.get("district")
        rec = recommend_markets(target_crop, farmer_district=district)
        forecast = rec.get("forecast_summary", {})
        top_market = rec.get("top_market")
        crop_lbl = _crop_label(target_crop, language)

        if top_market:
            if language == "kn":
                reply = (
                    f"**{crop_lbl} ಮಾರುಕಟ್ಟೆ ಮಾಹಿತಿ (ಮಾದರಿ ಡೆಮೊ ಡೇಟಾ):**\n"
                    f"• ಪ್ರಸ್ತುತ ಸರಾಸರಿ ದರ: **₹{forecast.get('current_price')}/{top_market['unit']}**\n"
                    f"• ಉತ್ತಮ ಮಾರುಕಟ್ಟೆ: **{top_market['market_name']} ({top_market['district']})** — "
                    f"**₹{top_market['modal_price']}/{top_market['unit']}** (ಬೇಡಿಕೆ: {top_market['demand_index']}/100)\n"
                    f"• 7-ದಿನದ ಅಂದಾಜು: **₹{forecast.get('predicted_price_7d')}/{top_market['unit']}** ({forecast.get('change_percent'):+.2f}%)\n"
                    f"• *(ಸೂಚನೆ: ಇದು ಮಾದರಿ ಡೆಮೊ ಡೇಟಾ, ನೇರ ಸರ್ಕಾರಿ ದರವಲ್ಲ.)*"
                )
            elif language == "hi":
                reply = (
                    f"**{crop_lbl} बाज़ार जानकारी (नमूना डेमो डेटा):**\n"
                    f"• वर्तमान औसत भाव: **₹{forecast.get('current_price')}/{top_market['unit']}**\n"
                    f"• अनुशंसित मंडी: **{top_market['market_name']} ({top_market['district']})** — "
                    f"**₹{top_market['modal_price']}/{top_market['unit']}** (मांग: {top_market['demand_index']}/100)\n"
                    f"• 7-दिन का अनुमान: **₹{forecast.get('predicted_price_7d')}/{top_market['unit']}** ({forecast.get('change_percent'):+.2f}%)\n"
                    f"• *(नोट: यह नमूना डेटा है, लाइव सरकारी मंडी भाव नहीं।)*"
                )
            else:
                reply = (
                    f"**{target_crop} Market Insight (Sample Demonstration Data):**\n"
                    f"• Current Sample Average Price: **₹{forecast.get('current_price')}/{top_market['unit']}**\n"
                    f"• Top Recommended Market: **{top_market['market_name']} ({top_market['district']})** at "
                    f"**₹{top_market['modal_price']}/{top_market['unit']}** (Demand Index: {top_market['demand_index']}/100)\n"
                    f"• 7-Day Trend Projection: **₹{forecast.get('predicted_price_7d')}/{top_market['unit']}** "
                    f"({forecast.get('trend_direction')}, {forecast.get('change_percent'):+.2f}%)\n"
                    f"• Advice: {forecast.get('recommendation')}"
                )
        else:
            reply = _reply_unsupported_crop(target_crop, language)
        return _format_response(reply, language, "local_rule_based", suggestions, ctx, intent)

    # 10. General agriculture guidance
    if intent == "general_agriculture":
        if language == "kn":
            reply = (
                "ಕೃಷಿ ಉತ್ತಮ ಅಭ್ಯಾಸಗಳು: ಧಾನ್ಯಗಳನ್ನು 12–13% ತೇವಾಂಶಕ್ಕಿಂತ ಕಡಿಮೆ ಇರುವಂತೆ ಒಣಗಿಸಿ ಗ್ರೇಡ್ A+ ಗುಣಮಟ್ಟದಲ್ಲಿ ಪಟ್ಟಿ ಮಾಡಿದರೆ ಹೆಚ್ಚಿನ ಬಿಡ್ ಸಿಗುತ್ತದೆ. "
                "ಹನಿ ನೀರಾವರಿ ಮತ್ತು ಮಣ್ಣು ಪರೀಕ್ಷೆಯಿಂದ ಇಳುವರಿ ಹೆಚ್ಚಿಸಬಹುದು."
            )
        elif language == "hi":
            reply = (
                "कृषि सलाह: अनाज को 12–13% से कम नमी पर सुखाकर ग्रेड A+ के रूप में सूचीबद्ध करने से खरीदारों से बेहतर बोली मिलती है। "
                "ड्रिप सिंचाई और मृदा परीक्षण से उपज और गुणवत्ता दोनों बढ़ते हैं।"
            )
        else:
            reply = (
                "Farming Tip: Sun-drying grains below 12–13% moisture, sorting produce into uniform Grade A/A+ lots, "
                "and checking regional demand on Market Intelligence before setting your minimum price helps attract higher competitive bids."
            )
        return _format_response(reply, language, "local_rule_based", suggestions, ctx, intent)

    # 11. Explicit greeting ONLY when user greets
    if intent == "greeting":
        name_part = f", {user.name}" if user else ""
        if language == "kn":
            reply = f"ನಮಸ್ಕಾರ{name_part}! ಬೆಳೆ ಬೆಲೆ, ಮಾರುಕಟ್ಟೆ ಹೋಲಿಕೆ, ನಿಮ್ಮ ಬಿಡ್‌ಗಳು, ವಹಿವಾಟು ಅಥವಾ ರಿವಾರ್ಡ್ ಪಾಯಿಂಟ್ಸ್ ಬಗ್ಗೆ ಕೇಳಿ."
        elif language == "hi":
            reply = f"नमस्ते{name_part}! मुझसे फसल भाव, मंडी तुलना, आपकी बोलियाँ, लेन-देन या रिवॉर्ड अंकों के बारे में पूछें।"
        else:
            reply = f"Hello{name_part}! Ask me about specific crop prices, market comparisons, your bids, transactions, wallet, or reward points."
        return _format_response(reply, language, "local_rule_based", suggestions, ctx, intent)

    # 12. Unclear / unsupported question -> clarify instead of repeating welcome
    if language == "kn":
        reply = (
            f"ನಿಮ್ಮ ಪ್ರಶ್ನೆ (\"{q}\") ಸ್ಪಷ್ಟವಾಗಿಲ್ಲ. ದಯವಿಟ್ಟು ಬೆಳೆಯ ಹೆಸರು (ಉದಾ: ಟೊಮ್ಯಾಟೊ, ಅಕ್ಕಿ, ಈರುಳ್ಳಿ, ಅಡಿಕೆ) ಅಥವಾ ವಿಷಯವನ್ನು (ಬಿಡ್, ವಹಿವಾಟು, ರಿವಾರ್ಡ್ ಪಾಯಿಂಟ್ಸ್, ವ್ಯಾಲೆಟ್, ಉಪಕರಣ) ತಿಳಿಸಿ."
        )
    elif language == "hi":
        reply = (
            f"आपका प्रश्न (\"{q}\") स्पष्ट नहीं हो सका। कृपया फसल का नाम (जैसे टमाटर, चावल, प्याज) या विषय (बोली, लेन-देन, रिवॉर्ड अंक, वॉलेट, उपकरण) बताएं।"
        )
    else:
        reply = (
            f"I couldn't match \"{q}\" to a specific crop or platform topic. "
            f"Could you mention a crop (e.g., Tomato, Rice, Onion, Wheat, Cotton) or ask about your bids, listings, reward points, transactions, wallet, or equipment?"
        )
    return _format_response(reply, language, "local_rule_based", suggestions, ctx, "unclear")


def _format_response(reply: str, language: str, mode: str, suggestions: list, context_used: dict, intent: str):
    return {
        "reply": reply,
        "mode": mode,
        "intent": intent,
        "model_label": "Local Rule-Based + SQLite Market Engine" if mode == "local_rule_based" else "Google Gemini + App Context",
        "is_simulated_market_data": True,
        "language": language,
        "suggestions": suggestions,
        "context_summary": {
            "role": context_used.get("role"),
            "reward_points": context_used.get("reward_points"),
            "listings_count": len(context_used.get("listings", [])) if "listings" in context_used else None,
        },
    }


def ask_agrisathi(query: str, user: User = None, language: str = "en"):
    """
    Query AgriSathi AI.
    Uses optional Google Gemini API if GEMINI_API_KEY is configured;
    always falls back gracefully to local multilingual intent + SQLite database engine.
    """
    api_key = current_app.config.get("GEMINI_API_KEY", "")
    model = current_app.config.get("GEMINI_MODEL", "gemini-2.5-flash")

    if not api_key:
        return _local_rule_based_reply(query, user, language)

    ctx = _build_user_context(user)
    crop = _detect_crop(query)
    intent = _classify_intent(query, crop)
    market_rec = (
        recommend_markets(crop, farmer_district=ctx.get("district"))
        if crop and crop in SUPPORTED_MARKET_CROPS
        else None
    )
    system_prompt = (
        "You are AgriSathi AI, an agricultural marketplace assistant for Indian farmers on AgriConnect AI. "
        "Respond concisely in the requested language code. Never invent crop prices if market data is unavailable. "
        "Clearly state when market prices are from the prototype sample dataset rather than live government feeds. "
        f"Language code: {language}. Detected intent: {intent}. Detected crop: {crop}. "
        f"Authenticated user context: {ctx}. "
        f"Sample market context: {market_rec}."
    )

    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        payload = {
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": f"{system_prompt}\n\nUser question: {query}"}],
                }
            ],
            "generationConfig": {"temperature": 0.4, "maxOutputTokens": 450},
        }
        resp = requests.post(url, json=payload, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        candidates = data.get("candidates", [])
        if candidates:
            parts = candidates[0].get("content", {}).get("parts", [])
            text = "".join(p.get("text", "") for p in parts).strip()
            if text:
                return _format_response(
                    text,
                    language,
                    "gemini",
                    SUGGESTIONS_BY_LANG.get(language, SUGGESTIONS_BY_LANG["en"]),
                    ctx,
                    intent,
                )
    except Exception:
        pass

    return _local_rule_based_reply(query, user, language)
