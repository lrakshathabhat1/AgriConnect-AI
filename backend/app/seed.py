import json
from datetime import datetime, timedelta, timezone
from app.extensions import db
from app.models import (
    User,
    FarmerProfile,
    BuyerProfile,
    Notification,
    ProductListing,
    MarketPriceHistory,
    Bid,
    Transaction,
    Wallet,
    WalletTransaction,
    RewardAccount,
    RewardTransaction,
    Equipment,
    EquipmentOrder,
)


def seed_database():
    """Populate realistic Indian demonstration data if the database is empty."""
    if User.query.first() is not None:
        return

    now = datetime.now(timezone.utc)

    # 1. Users: 3 Farmers, 3 Buyers, 1 Admin
    farmer1 = User(
        name="Ravi Kumar",
        mobile="9845011111",
        email="ravi.farmer@demo.agriconnect.in",
        role="farmer",
        preferred_language="kn",
        is_active=True,
        is_demo=True,
    )
    farmer1.set_password("Farmer@123")

    farmer2 = User(
        name="Lakshmi Devi",
        mobile="9845022222",
        email="lakshmi.farmer@demo.agriconnect.in",
        role="farmer",
        preferred_language="hi",
        is_active=True,
        is_demo=True,
    )
    farmer2.set_password("Farmer@123")

    farmer3 = User(
        name="Basavaraj Patil",
        mobile="9845033333",
        email="basavaraj.farmer@demo.agriconnect.in",
        role="farmer",
        preferred_language="en",
        is_active=True,
        is_demo=True,
    )
    farmer3.set_password("Farmer@123")

    buyer1 = User(
        name="Arjun Mehta",
        mobile="9880011111",
        email="arjun.buyer@demo.agriconnect.in",
        role="buyer",
        preferred_language="en",
        is_active=True,
        is_demo=True,
    )
    buyer1.set_password("Buyer@123")

    buyer2 = User(
        name="Priya Nair",
        mobile="9880022222",
        email="priya.buyer@demo.agriconnect.in",
        role="buyer",
        preferred_language="en",
        is_active=True,
        is_demo=True,
    )
    buyer2.set_password("Buyer@123")

    buyer3 = User(
        name="Karthik Shetty",
        mobile="9880033333",
        email="karthik.buyer@demo.agriconnect.in",
        role="buyer",
        preferred_language="kn",
        is_active=True,
        is_demo=True,
    )
    buyer3.set_password("Buyer@123")

    admin1 = User(
        name="Platform Admin",
        mobile="9900099000",
        email="admin@demo.agriconnect.in",
        role="admin",
        preferred_language="en",
        is_active=True,
        is_demo=True,
    )
    admin1.set_password("Admin@123")

    db.session.add_all([farmer1, farmer2, farmer3, buyer1, buyer2, buyer3, admin1])
    db.session.flush()

    # 2. Profiles
    db.session.add_all(
        [
            FarmerProfile(
                user_id=farmer1.id,
                state="Karnataka",
                district="Shivamogga",
                village="Tirthahalli",
                main_crops="Rice, Tomato, Chilli, Maize",
                farmer_type="Medium Farmer",
                farm_size_acres=4.5,
                profile_completed=True,
            ),
            FarmerProfile(
                user_id=farmer2.id,
                state="Karnataka",
                district="Mysuru",
                village="Nanjangud",
                main_crops="Onion, Tomato, Sugarcane",
                farmer_type="Smallholder",
                farm_size_acres=2.5,
                profile_completed=True,
            ),
            FarmerProfile(
                user_id=farmer3.id,
                state="Karnataka",
                district="Davanagere",
                village="Harihara",
                main_crops="Cotton, Wheat, Groundnut, Potato",
                farmer_type="Organic Certified",
                farm_size_acres=6.0,
                profile_completed=True,
            ),
            BuyerProfile(
                user_id=buyer1.id,
                business_name="Kaveri Fresh Mart Pvt Ltd",
                buyer_type="Wholesaler",
                location="Yeshwanthpur APMC, Bengaluru",
                state="Karnataka",
                district="Bengaluru",
                verified=True,
            ),
            BuyerProfile(
                user_id=buyer2.id,
                business_name="Deccan Agro Mills",
                buyer_type="Agri Company",
                location="APMC Yard, Hubballi",
                state="Karnataka",
                district="Hubballi",
                verified=True,
            ),
            BuyerProfile(
                user_id=buyer3.id,
                business_name="Sahyadri Farm Retail",
                buyer_type="Retailer",
                location="BM Road, Hassan",
                state="Karnataka",
                district="Hassan",
                verified=True,
            ),
        ]
    )

    # 3. Buyer Wallets (Demo Sandbox Balances)
    w1 = Wallet(user_id=buyer1.id, balance=125000.0, currency="INR")
    w2 = Wallet(user_id=buyer2.id, balance=210000.0, currency="INR")
    w3 = Wallet(user_id=buyer3.id, balance=65000.0, currency="INR")
    db.session.add_all([w1, w2, w3])
    db.session.flush()

    db.session.add_all(
        [
            WalletTransaction(
                wallet_id=w1.id,
                tx_type="credit",
                amount=150000.0,
                balance_after=150000.0,
                description="Initial Demo Wallet Top-up (Simulated UPI)",
                payment_method="Simulated UPI Sandbox",
                reference_code="WLT-DEMO-1001",
                status="completed",
            ),
            WalletTransaction(
                wallet_id=w1.id,
                tx_type="debit",
                amount=25000.0,
                balance_after=125000.0,
                description="Payment for Accepted Bid TXN-DEMO-0001 (Rice)",
                payment_method="Demo Prepaid Wallet",
                reference_code="WLT-DEMO-1002",
                status="completed",
            ),
            WalletTransaction(
                wallet_id=w2.id,
                tx_type="credit",
                amount=210000.0,
                balance_after=210000.0,
                description="Demo Corporate Escrow Top-up (Simulated NEFT)",
                payment_method="Simulated Bank Sandbox",
                reference_code="WLT-DEMO-2001",
                status="completed",
            ),
            WalletTransaction(
                wallet_id=w3.id,
                tx_type="credit",
                amount=65000.0,
                balance_after=65000.0,
                description="Demo Retail Wallet Top-up",
                payment_method="Simulated UPI Sandbox",
                reference_code="WLT-DEMO-3001",
                status="completed",
            ),
        ]
    )

    # 4. Farmer Reward Accounts
    r1 = RewardAccount(user_id=farmer1.id, available_points=190, total_earned=190, total_redeemed=0)
    r2 = RewardAccount(user_id=farmer2.id, available_points=90, total_earned=90, total_redeemed=0)
    r3 = RewardAccount(user_id=farmer3.id, available_points=90, total_earned=90, total_redeemed=0)
    db.session.add_all([r1, r2, r3])
    db.session.flush()

    db.session.add_all(
        [
            RewardTransaction(
                reward_account_id=r1.id,
                tx_type="earn",
                points=50,
                reason="Profile registration completed",
                action_key="profile_complete",
            ),
            RewardTransaction(
                reward_account_id=r1.id,
                tx_type="earn",
                points=40,
                reason="Published 4 verified crop listings",
                action_key="seed_listings_f1",
            ),
            RewardTransaction(
                reward_account_id=r1.id,
                tx_type="earn",
                points=100,
                reason="Completed direct trade TXN-DEMO-0001",
                action_key="seed_txn_1",
            ),
            RewardTransaction(
                reward_account_id=r2.id,
                tx_type="earn",
                points=50,
                reason="Profile registration completed",
                action_key="profile_complete",
            ),
            RewardTransaction(
                reward_account_id=r2.id,
                tx_type="earn",
                points=40,
                reason="Published 4 verified crop listings",
                action_key="seed_listings_f2",
            ),
            RewardTransaction(
                reward_account_id=r3.id,
                tx_type="earn",
                points=50,
                reason="Profile registration completed",
                action_key="profile_complete",
            ),
            RewardTransaction(
                reward_account_id=r3.id,
                tx_type="earn",
                points=40,
                reason="Published 4 verified crop listings",
                action_key="seed_listings_f3",
            ),
        ]
    )

    # 5. 12 Agricultural Listings (including 10 requested crops + 2 extra regional lots)
    listings = [
        ProductListing(
            farmer_id=farmer1.id,
            crop_name="Tomato",
            category="Vegetables",
            image_url="/images/crop-tomato.svg",
            quantity=25.0,
            unit="quintal",
            quality_grade="Grade A+",
            harvest_date="2026-11-28",
            min_price=1900.0,
            expected_price=2450.0,
            current_highest_bid=2320.0,
            bid_count=3,
            state="Karnataka",
            district="Shivamogga",
            delivery_info="Farm gate pickup in Tirthahalli or Shivamogga APMC drop",
            description="Fresh vine-ripened hybrid tomatoes harvested this week. Uniform bright red grade ideal for retail & wholesale.",
            status="open",
        ),
        ProductListing(
            farmer_id=farmer1.id,
            crop_name="Rice",
            category="Grains",
            image_url="/images/crop-rice.svg",
            quantity=40.0,
            unit="quintal",
            quality_grade="Grade A",
            harvest_date="2026-11-22",
            min_price=2850.0,
            expected_price=3300.0,
            current_highest_bid=3180.0,
            bid_count=2,
            state="Karnataka",
            district="Shivamogga",
            delivery_info="Packed in 50kg gunny bags, ready for loading",
            description="Premium Sona Masoori paddy/rice lot, moisture under 12%, cleaned and sun-dried.",
            status="open",
        ),
        ProductListing(
            farmer_id=farmer2.id,
            crop_name="Onion",
            category="Vegetables",
            image_url="/images/crop-onion.svg",
            quantity=30.0,
            unit="quintal",
            quality_grade="Grade A",
            harvest_date="2026-11-25",
            min_price=2100.0,
            expected_price=2600.0,
            current_highest_bid=2480.0,
            bid_count=2,
            state="Karnataka",
            district="Mysuru",
            delivery_info="Buyer pickup from Nanjangud storage shed",
            description="Well-cured red onions with tight outer skin and zero moisture spoilage.",
            status="open",
        ),
        ProductListing(
            farmer_id=farmer3.id,
            crop_name="Wheat",
            category="Grains",
            image_url="/images/crop-wheat.svg",
            quantity=50.0,
            unit="quintal",
            quality_grade="Grade A+",
            harvest_date="2026-11-20",
            min_price=2400.0,
            expected_price=2750.0,
            current_highest_bid=2640.0,
            bid_count=2,
            state="Karnataka",
            district="Davanagere",
            delivery_info="Transport support within 100 km radius",
            description="High-protein Sharbati wheat lot, machine-cleaned and moisture-tested.",
            status="open",
        ),
        ProductListing(
            farmer_id=farmer3.id,
            crop_name="Cotton",
            category="Cash Crops",
            image_url="/images/crop-cotton.svg",
            quantity=18.0,
            unit="quintal",
            quality_grade="Grade A+",
            harvest_date="2026-11-18",
            min_price=6700.0,
            expected_price=7400.0,
            current_highest_bid=7150.0,
            bid_count=2,
            state="Karnataka",
            district="Hubballi",
            delivery_info="Baled and stored at dry warehouse near Hubballi",
            description="Long-staple clean white cotton with low trash content.",
            status="open",
        ),
        ProductListing(
            farmer_id=farmer2.id,
            crop_name="Sugarcane",
            category="Cash Crops",
            image_url="/images/crop-sugarcane.svg",
            quantity=15.0,
            unit="tonne",
            quality_grade="Grade A",
            harvest_date="2026-11-27",
            min_price=3100.0,
            expected_price=3450.0,
            current_highest_bid=3300.0,
            bid_count=1,
            state="Karnataka",
            district="Belagavi",
            delivery_info="Direct mill trailer loading available",
            description="High-brix CO-86032 sugarcane harvest ready for crushing.",
            status="open",
        ),
        ProductListing(
            farmer_id=farmer1.id,
            crop_name="Maize",
            category="Grains",
            image_url="/images/crop-maize.svg",
            quantity=35.0,
            unit="quintal",
            quality_grade="Grade A",
            harvest_date="2026-11-24",
            min_price=1950.0,
            expected_price=2280.0,
            current_highest_bid=2150.0,
            bid_count=1,
            state="Karnataka",
            district="Hassan",
            delivery_info="Available in 50kg PP bags",
            description="Yellow feed & food-grade maize kernels, 13% moisture.",
            status="open",
        ),
        ProductListing(
            farmer_id=farmer3.id,
            crop_name="Potato",
            category="Vegetables",
            image_url="/images/crop-potato.svg",
            quantity=28.0,
            unit="quintal",
            quality_grade="Grade A",
            harvest_date="2026-11-26",
            min_price=1550.0,
            expected_price=1900.0,
            current_highest_bid=1780.0,
            bid_count=1,
            state="Karnataka",
            district="Hassan",
            delivery_info="Cold-sorted mesh bags at Hassan collection center",
            description="Uniform medium-large Jyoti potatoes suitable for wholesale markets.",
            status="open",
        ),
        ProductListing(
            farmer_id=farmer3.id,
            crop_name="Groundnut",
            category="Oilseeds",
            image_url="/images/crop-groundnut.svg",
            quantity=22.0,
            unit="quintal",
            quality_grade="Organic",
            harvest_date="2026-11-21",
            min_price=5800.0,
            expected_price=6500.0,
            current_highest_bid=6250.0,
            bid_count=1,
            state="Karnataka",
            district="Davanagere",
            delivery_info="Farm pickup or local transport",
            description="Organic dry-pod groundnut with high oil yield.",
            status="open",
        ),
        ProductListing(
            farmer_id=farmer1.id,
            crop_name="Chilli",
            category="Spices",
            image_url="/images/crop-chilli.svg",
            quantity=12.0,
            unit="quintal",
            quality_grade="Grade A+",
            harvest_date="2026-11-19",
            min_price=14500.0,
            expected_price=16800.0,
            current_highest_bid=15900.0,
            bid_count=1,
            state="Karnataka",
            district="Byadgi",
            delivery_info="Packed in dry spice sacks",
            description="Aromatic Byadgi Kaddi red chillies with deep natural color.",
            status="open",
        ),
        ProductListing(
            farmer_id=farmer2.id,
            crop_name="Tomato",
            category="Vegetables",
            image_url="/images/crop-tomato.svg",
            quantity=16.0,
            unit="quintal",
            quality_grade="Grade B",
            harvest_date="2026-11-29",
            min_price=1700.0,
            expected_price=2100.0,
            current_highest_bid=0.0,
            bid_count=0,
            state="Karnataka",
            district="Bengaluru",
            delivery_info="Direct morning dispatch to Bengaluru market",
            description="Freshly picked local tomatoes for processing and quick retail.",
            status="open",
        ),
        # Closed historical listing for completed transaction demo
        ProductListing(
            farmer_id=farmer1.id,
            crop_name="Rice",
            category="Grains",
            image_url="/images/crop-rice.svg",
            quantity=10.0,
            unit="quintal",
            quality_grade="Grade A+",
            harvest_date="2026-11-10",
            min_price=2300.0,
            expected_price=2550.0,
            current_highest_bid=2500.0,
            bid_count=2,
            state="Karnataka",
            district="Shivamogga",
            delivery_info="Delivered to Bengaluru",
            description="Completed sample trade of aged Sona Masoori rice.",
            status="closed",
        ),
    ]
    db.session.add_all(listings)
    db.session.flush()

    # 6. 18 Sample Bids across listings
    b_tomato_1 = Bid(listing_id=listings[0].id, buyer_id=buyer3.id, amount=2050.0, quantity=25.0, delivery_notes="Pickup within 24 hrs", status="outbid")
    b_tomato_2 = Bid(listing_id=listings[0].id, buyer_id=buyer2.id, amount=2200.0, quantity=25.0, delivery_notes="Direct APMC collection", status="outbid")
    b_tomato_3 = Bid(listing_id=listings[0].id, buyer_id=buyer1.id, amount=2320.0, quantity=25.0, delivery_notes="Express refrigerated van pickup", status="active")

    b_rice_1 = Bid(listing_id=listings[1].id, buyer_id=buyer3.id, amount=3020.0, quantity=40.0, delivery_notes="Gunny bag loading included", status="outbid")
    b_rice_2 = Bid(listing_id=listings[1].id, buyer_id=buyer2.id, amount=3180.0, quantity=40.0, delivery_notes="Mill truck pickup", status="active")

    b_onion_1 = Bid(listing_id=listings[2].id, buyer_id=buyer1.id, amount=2350.0, quantity=30.0, delivery_notes="Immediate settlement", status="outbid")
    b_onion_2 = Bid(listing_id=listings[2].id, buyer_id=buyer3.id, amount=2480.0, quantity=30.0, delivery_notes="Hassan retail dispatch", status="active")

    b_wheat_1 = Bid(listing_id=listings[3].id, buyer_id=buyer1.id, amount=2520.0, quantity=50.0, delivery_notes="Standard truck pickup", status="outbid")
    b_wheat_2 = Bid(listing_id=listings[3].id, buyer_id=buyer2.id, amount=2640.0, quantity=50.0, delivery_notes="Mill weighbridge pickup", status="active")

    b_cotton_1 = Bid(listing_id=listings[4].id, buyer_id=buyer1.id, amount=6900.0, quantity=18.0, delivery_notes="Warehouse pickup", status="outbid")
    b_cotton_2 = Bid(listing_id=listings[4].id, buyer_id=buyer2.id, amount=7150.0, quantity=18.0, delivery_notes="Ginning mill transport", status="active")

    b_cane_1 = Bid(listing_id=listings[5].id, buyer_id=buyer2.id, amount=3300.0, quantity=15.0, delivery_notes="Mill crusher slot booked", status="active")
    b_maize_1 = Bid(listing_id=listings[6].id, buyer_id=buyer2.id, amount=2150.0, quantity=35.0, delivery_notes="Feed plant collection", status="active")
    b_potato_1 = Bid(listing_id=listings[7].id, buyer_id=buyer3.id, amount=1780.0, quantity=28.0, delivery_notes="Retail crate loading", status="active")
    b_gnut_1 = Bid(listing_id=listings[8].id, buyer_id=buyer2.id, amount=6250.0, quantity=22.0, delivery_notes="Oil mill pickup", status="active")
    b_chilli_1 = Bid(listing_id=listings[9].id, buyer_id=buyer1.id, amount=15900.0, quantity=12.0, delivery_notes="Spice warehouse dispatch", status="active")

    # Closed listing bids
    b_closed_1 = Bid(listing_id=listings[11].id, buyer_id=buyer3.id, amount=2400.0, quantity=10.0, delivery_notes="Pickup Mysuru", status="rejected")
    b_closed_2 = Bid(listing_id=listings[11].id, buyer_id=buyer1.id, amount=2500.0, quantity=10.0, delivery_notes="Direct Bengaluru dispatch", status="accepted")

    all_bids = [
        b_tomato_1, b_tomato_2, b_tomato_3,
        b_rice_1, b_rice_2,
        b_onion_1, b_onion_2,
        b_wheat_1, b_wheat_2,
        b_cotton_1, b_cotton_2,
        b_cane_1, b_maize_1, b_potato_1, b_gnut_1, b_chilli_1,
        b_closed_1, b_closed_2,
    ]
    db.session.add_all(all_bids)
    db.session.flush()

    listings[11].accepted_bid_id = b_closed_2.id

    # 7. Completed Sample Transaction
    txn1 = Transaction(
        reference_code="TXN-DEMO-0001",
        listing_id=listings[11].id,
        bid_id=b_closed_2.id,
        farmer_id=farmer1.id,
        buyer_id=buyer1.id,
        crop_name="Rice",
        quantity=10.0,
        unit="quintal",
        agreed_price_per_unit=2500.0,
        total_amount=25000.0,
        payment_status="paid",
        transaction_status="completed",
        payment_method="demo_wallet",
        receipt_notes="Simulated Hackathon Sandbox Settlement — Paid via Buyer Prepaid Wallet",
        paid_at=now - timedelta(days=2),
    )
    db.session.add(txn1)

    # 8. Equipment Products (7 categories, 8 items)
    equipment_items = [
        Equipment(
            name="High-Yield Hybrid Paddy Seeds (10 kg)",
            category="Seeds",
            price=1450.0,
            discount_percent=15.0,
            sponsor_label="Sample Sponsor Offer: Sahyadri AgriSeeds (Demo)",
            company_offer_text="15% Farmer Direct Subsidy + Up to 150 Reward Points Off",
            image_url="/images/eq-seeds.svg",
            description="Drought-tolerant medium-duration paddy seed variety suited for Karnataka and South Indian belts.",
            specifications_json=json.dumps({"Weight": "10 kg", "Germination": "92% min", "Maturity": "125 days"}),
            stock=60,
            reward_eligible=True,
            max_reward_discount_points=150,
        ),
        Equipment(
            name="Organic Neem-Coated Bio Fertilizer (50 kg)",
            category="Fertilizers",
            price=980.0,
            discount_percent=12.0,
            sponsor_label="Sample Sponsor Offer: GreenSoil Nutrients (Demo)",
            company_offer_text="12% Cooperative Discount for Registered Farmers",
            image_url="/images/eq-fertilizer.svg",
            description="Balanced slow-release organic NPK enrichment with micronutrients for vegetables and grains.",
            specifications_json=json.dumps({"Weight": "50 kg", "Type": "Organic Enriched", "Application": "Basal & Top Dress"}),
            stock=80,
            reward_eligible=True,
            max_reward_discount_points=120,
        ),
        Equipment(
            name="Solar Knapsack Power Sprayer (16 Litre)",
            category="Sprayers",
            price=4200.0,
            discount_percent=18.0,
            sponsor_label="Sample Sponsor Offer: KisanTech Tools (Demo)",
            company_offer_text="18% Seasonal Launch Offer + Reward Redemption",
            image_url="/images/eq-sprayer.svg",
            description="Dual battery + solar-rechargeable agricultural sprayer with brass adjustable nozzles.",
            specifications_json=json.dumps({"Tank": "16 L", "Battery": "12V 12Ah", "Pressure": "0.45 MPa"}),
            stock=25,
            reward_eligible=True,
            max_reward_discount_points=300,
        ),
        Equipment(
            name="Drip Irrigation Kit (1 Acre Vegetable Pack)",
            category="Irrigation Equipment",
            price=11500.0,
            discount_percent=20.0,
            sponsor_label="Sample Sponsor Offer: JalDhara Micro-Irrigation (Demo)",
            company_offer_text="20% Water-Saver Demo Offer + 500 Max Points",
            image_url="/images/eq-irrigation.svg",
            description="Complete 16mm inline drip lateral kit with screen filter, venturi injector, and fittings.",
            specifications_json=json.dumps({"Coverage": "1 Acre", "Emitter Spacing": "40 cm", "Flow": "2 LPH"}),
            stock=18,
            reward_eligible=True,
            max_reward_discount_points=500,
        ),
        Equipment(
            name="Forged Steel Multi-Crop Hand Weeder & Hoe Set",
            category="Farming Tools",
            price=1650.0,
            discount_percent=10.0,
            sponsor_label="Sample Sponsor Offer: KrishiCraft Implements (Demo)",
            company_offer_text="10% Direct Farmer Price",
            image_url="/images/eq-tools.svg",
            description="Ergonomic rust-resistant carbon steel wheel hoe and hand weeding combo.",
            specifications_json=json.dumps({"Material": "Tempered Carbon Steel", "Weight": "3.2 kg", "Warranty": "1 Year"}),
            stock=45,
            reward_eligible=True,
            max_reward_discount_points=150,
        ),
        Equipment(
            name="Tractor Mounted 5-Tyne Cultivator Attachment",
            category="Tractors & Accessories",
            price=24500.0,
            discount_percent=10.0,
            sponsor_label="Sample Sponsor Offer: Deccan Farm Machinery (Demo)",
            company_offer_text="10% Demo Partner Rebate + 500 Reward Points Off",
            image_url="/images/eq-tractor.svg",
            description="Heavy-duty spring-loaded 5-tyne cultivator compatible with 30–50 HP tractors.",
            specifications_json=json.dumps({"Tynes": "5 Spring Loaded", "Hitch": "Cat-I/II 3-Point", "Weight": "165 kg"}),
            stock=8,
            reward_eligible=True,
            max_reward_discount_points=500,
        ),
        Equipment(
            name="Portable Brush Cutter & Paddy Harvester",
            category="Harvesting Equipment",
            price=13800.0,
            discount_percent=14.0,
            sponsor_label="Sample Sponsor Offer: HarvestPro India (Demo)",
            company_offer_text="14% Harvest Season Offer",
            image_url="/images/eq-harvester.svg",
            description="Lightweight 52cc crop harvester with grain collector guard for paddy and wheat.",
            specifications_json=json.dumps({"Engine": "52cc 2-Stroke", "Blade": "80T Circular + Guard", "Weight": "7.8 kg"}),
            stock=14,
            reward_eligible=True,
            max_reward_discount_points=400,
        ),
        Equipment(
            name="Digital Grain Moisture Meter",
            category="Farming Tools",
            price=3100.0,
            discount_percent=15.0,
            sponsor_label="Sample Sponsor Offer: AgriSense Lab (Demo)",
            company_offer_text="15% Quality-Grading Farmer Discount",
            image_url="/images/eq-tools.svg",
            description="Instant handheld moisture tester for rice, wheat, maize, and groundnut before bidding.",
            specifications_json=json.dumps({"Range": "8% - 40%", "Accuracy": "+/- 0.5%", "Display": "Backlit LCD"}),
            stock=30,
            reward_eligible=True,
            max_reward_discount_points=250,
        ),
    ]
    db.session.add_all(equipment_items)
    db.session.flush()

    # Sample Equipment Order
    db.session.add(
        EquipmentOrder(
            order_code="EQP-DEMO-001",
            user_id=farmer1.id,
            total_mrp=1450.0,
            sponsor_discount=217.5,
            reward_points_used=0,
            reward_discount_amount=0.0,
            final_amount=1232.5,
            payment_method="Simulated Demo Checkout",
            status="delivered",
            shipping_address="Tirthahalli, Shivamogga, Karnataka",
            items_json=json.dumps(
                [{"equipment_id": equipment_items[0].id, "name": equipment_items[0].name, "qty": 1, "unit_price": 1232.5}]
            ),
        )
    )

    # 9. Sample Market Price History (Simulated Karnataka & National Mandis across 6 weekly points)
    sample_markets = {
        "Tomato": [
            ("Shivamogga APMC", "Shivamogga", [1850, 1940, 2020, 2100, 2180, 2290], 82),
            ("Bengaluru Binny Mill", "Bengaluru", [2100, 2200, 2280, 2360, 2450, 2560], 91),
            ("Mysuru Bandipalya", "Mysuru", [1900, 1980, 2040, 2120, 2200, 2310], 84),
        ],
        "Onion": [
            ("Mysuru Bandipalya", "Mysuru", [2200, 2250, 2320, 2380, 2440, 2510], 85),
            ("Hubballi Amargol APMC", "Hubballi", [2300, 2380, 2410, 2490, 2560, 2640], 88),
            ("Bengaluru Yeshwanthpur", "Bengaluru", [2350, 2400, 2460, 2520, 2590, 2680], 90),
        ],
        "Rice": [
            ("Shivamogga APMC", "Shivamogga", [2950, 2980, 3020, 3080, 3140, 3210], 78),
            ("Davanagere APMC", "Davanagere", [3000, 3040, 3090, 3150, 3210, 3280], 81),
            ("Bengaluru APMC", "Bengaluru", [3120, 3160, 3220, 3280, 3340, 3420], 86),
        ],
        "Wheat": [
            ("Davanagere APMC", "Davanagere", [2580, 2590, 2600, 2610, 2625, 2640], 74),
            ("Belagavi APMC", "Belagavi", [2620, 2635, 2650, 2665, 2680, 2700], 77),
            ("Hubballi APMC", "Hubballi", [2600, 2610, 2620, 2635, 2650, 2670], 75),
        ],
        "Cotton": [
            ("Hubballi APMC", "Hubballi", [6900, 6950, 7020, 7100, 7180, 7260], 83),
            ("Davanagere APMC", "Davanagere", [6850, 6900, 6960, 7040, 7110, 7190], 80),
            ("Belagavi APMC", "Belagavi", [6820, 6880, 6930, 6990, 7060, 7140], 78),
        ],
        "Maize": [
            ("Hassan APMC", "Hassan", [2180, 2170, 2150, 2130, 2100, 2080], 68),
            ("Davanagere APMC", "Davanagere", [2220, 2200, 2180, 2160, 2140, 2120], 71),
            ("Shivamogga APMC", "Shivamogga", [2190, 2175, 2160, 2140, 2120, 2100], 69),
        ],
        "Potato": [
            ("Hassan APMC", "Hassan", [1650, 1680, 1710, 1740, 1780, 1820], 76),
            ("Bengaluru APMC", "Bengaluru", [1760, 1790, 1820, 1860, 1900, 1940], 82),
        ],
        "Groundnut": [
            ("Davanagere APMC", "Davanagere", [6000, 6080, 6150, 6220, 6290, 6360], 79),
            ("Hubballi APMC", "Hubballi", [6050, 6120, 6200, 6270, 6340, 6420], 81),
        ],
        "Chilli": [
            ("Byadgi Spice Market", "Hubballi", [15200, 15450, 15700, 15950, 16200, 16500], 92),
            ("Shivamogga APMC", "Shivamogga", [14900, 15100, 15350, 15600, 15850, 16100], 87),
        ],
        "Sugarcane": [
            ("Belagavi Cane Yard", "Belagavi", [3150, 3180, 3200, 3240, 3280, 3320], 80),
            ("Mysuru Sugar Zone", "Mysuru", [3100, 3140, 3180, 3210, 3250, 3290], 78),
        ],
    }

    base_dates = [
        (now - timedelta(days=35)).strftime("%Y-%m-%d"),
        (now - timedelta(days=28)).strftime("%Y-%m-%d"),
        (now - timedelta(days=21)).strftime("%Y-%m-%d"),
        (now - timedelta(days=14)).strftime("%Y-%m-%d"),
        (now - timedelta(days=7)).strftime("%Y-%m-%d"),
        now.strftime("%Y-%m-%d"),
    ]

    history_rows = []
    for crop_name, markets in sample_markets.items():
        unit = "tonne" if crop_name == "Sugarcane" else "quintal"
        for mkt_name, district, price_list, demand in markets:
            for d_str, modal in zip(base_dates, price_list):
                history_rows.append(
                    MarketPriceHistory(
                        crop_name=crop_name,
                        market_name=mkt_name,
                        state="Karnataka",
                        district=district,
                        modal_price=float(modal),
                        min_price=round(modal * 0.92, 2),
                        max_price=round(modal * 1.08, 2),
                        unit=unit,
                        demand_index=float(demand),
                        recorded_date=d_str,
                        is_simulated=True,
                    )
                )
    db.session.add_all(history_rows)

    # 10. Sample Notifications
    db.session.add_all(
        [
            Notification(
                user_id=farmer1.id,
                title="New Competitive Bid on Tomato",
                message="Kaveri Fresh Mart Pvt Ltd placed ₹2,320/quintal on your Tomato listing.",
                category="bid",
                reference_id=listings[0].id,
                is_read=False,
            ),
            Notification(
                user_id=farmer1.id,
                title="Reward Points Credited",
                message="You earned 100 AgriConnect loyalty points for completed transaction TXN-DEMO-0001.",
                category="reward",
                is_read=True,
            ),
            Notification(
                user_id=buyer1.id,
                title="Bid Accepted — Receipt Ready",
                message="Farmer Ravi Kumar accepted your bid of ₹2,500/quintal for Rice (TXN-DEMO-0001).",
                category="accepted",
                reference_id=listings[11].id,
                is_read=False,
            ),
            Notification(
                user_id=buyer2.id,
                title="Outbid Alert on Tomato",
                message="Another buyer placed a higher bid (₹2,320/quintal) on Tomato in Shivamogga.",
                category="outbid",
                reference_id=listings[0].id,
                is_read=False,
            ),
        ]
    )

    db.session.commit()
