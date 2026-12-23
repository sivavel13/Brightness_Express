"""Initial SQLite seed data and sync from All_Products_Ecommerce_Price_List.xlsx."""

import json
from typing import Dict
from urllib.parse import quote
from .database import db_session
from .excel_loader import load_excel_products, map_category_id


def _banner_url(filename: str) -> str:
    return f"/static/images/banners/{quote(filename)}"


def _product_url(filename: str) -> str:
    return f"/static/images/products/{quote(filename)}"


SLIDES = [
    {
        "id": 1,
        "title": "Everyday Essentials at Unbeatable Prices",
        "text": "Home, Baby, Beauty, Health & More — Save up to 50% off.",
        "cta": "Shop now",
        "to_path": "/shop",
        "image": _banner_url("Brightness Express Everyday Essentials Banner.png"),
        "full_banner": 1,
        "alt": (
            "Brightness Express — Everyday Essentials at Unbeatable Prices. "
            "Home, Baby, Beauty, Health and More. Save up to 50% off. Shop now."
        ),
        "sort_order": 1,
    },
    {
        "id": 2,
        "title": "Everything You Need & Baby & Personal Care Deals",
        "text": (
            "Discover everyday essentials for your home & family — "
            "up to 50% off, plus up to 40% off baby & personal care."
        ),
        "cta": "Shop the deals",
        "to_path": "/offers",
        "image": _banner_url("Brightness Express_ Everyday Essentials & Baby Care Deals.png"),
        "full_banner": 1,
        "alt": (
            "Brightness Express — Everything You Need, All in One Place (Up to 50% Off) and "
            "Special Offer on Baby & Personal Care (Up to 40% Off). Shop the deals."
        ),
        "sort_order": 2,
    },
]

CATEGORIES = [
    {
        "id": "home-kitchen",
        "name": "Home & Kitchen",
        "image": _product_url("Bacofoil Non-Stick Baking Paper Box.png"),
        "sort_order": 1,
    },
    {
        "id": "baby-kids",
        "name": "Baby & Kids",
        "image": _product_url("Pampers Fresh & Clean Wipes Pack.png"),
        "sort_order": 2,
    },
    {
        "id": "health-care",
        "name": "Health & Personal Care",
        "image": _product_url("Elastoplast Water-Resistant Plasters Package.png"),
        "sort_order": 3,
    },
    {
        "id": "beauty",
        "name": "Beauty & Personal Care",
        "image": _product_url("Head & Shoulders Itchy Scalp Shampoo.png"),
        "sort_order": 4,
    },
    {
        "id": "food",
        "name": "Food & Beverages",
        "image": _product_url("Cadbury Brunch Crunchy Peanut Bars.png"),
        "sort_order": 5,
    },
]

# Ordered and aligned with All_Products_Ecommerce_Price_List.xlsx (PROD-001 .. PROD-014).
PRODUCTS = [
    {
        "id": "duck-fresh-discs-marine-wave",
        "product_code": "PROD-001",
        "name": "Duck Fresh Discs Toilet Cleaner – Marine Wave Starter Pack",
        "brand": "Duck",
        "category_id": "home-kitchen",
        "category_path": "Home & Household → Cleaning Supplies → Toilet Cleaners",
        "product_type": "Toilet Cleaner / Toilet Freshener",
        "fragrance": "Marine Wave",
        "image": _product_url("Duck Marine Wave Toilet Cleaner Kit.png"),
        "price": 349,
        "original_price": 429,
        "rating": 4.6,
        "offer_active": 1,
        "featured": 1,
        "description": (
            "Keep your toilet fresh and clean with Duck Fresh Discs Marine Wave Starter Pack. "
            "Designed for convenient toilet cleaning with refreshing fragrance and easy application."
        ),
        "features": [
            "Powerful toilet cleaning.",
            "Marine Wave fragrance.",
            "Up to 50 days of cleaning as stated on the packaging.",
            "Easy-to-use starter dispenser.",
            "Helps maintain toilet freshness.",
            "Convenient home cleaning solution.",
        ],
        "full_description": [
            "Enjoy a fresher bathroom with Duck Fresh Discs Marine Wave Toilet Cleaner Starter Pack.",
            "This convenient cleaning system features an applicator dispenser and Fresh Discs designed to help clean your toilet with every flush.",
            "Its refreshing Marine Wave fragrance helps keep your bathroom smelling fresh.",
        ],
        "specifications": [
            {"label": "Product ID", "value": "PROD-001"},
            {"label": "Brand", "value": "Duck"},
            {"label": "Product Type", "value": "Toilet Cleaner / Toilet Freshener"},
            {"label": "Fragrance", "value": "Marine Wave"},
            {"label": "Package Includes", "value": "Starter kit with dispenser and cleaning discs, as supplied"},
        ],
        "keywords": (
            "PROD-001, Duck Fresh Discs, Duck Toilet Cleaner, Marine Wave Toilet Cleaner, "
            "Toilet Cleaning Discs, Bathroom Cleaning Products, SC Johnson Cleaning Products"
        ),
    },
    {
        "id": "pampers-fresh-clean-wipes",
        "product_code": "PROD-002",
        "name": "Pampers Fresh & Clean Baby Wipes – 52 Wipes",
        "brand": "Pampers",
        "category_id": "baby-kids",
        "category_path": "Baby & Kids → Baby Care → Baby Wipes",
        "product_type": "Baby Wipes",
        "pack_size": "52 Wipes",
        "image": _product_url("Pampers Fresh & Clean Wipes Pack.png"),
        "price": 199,
        "original_price": 249,
        "rating": 4.8,
        "offer_active": 1,
        "featured": 1,
        "description": (
            "Keep your baby's skin fresh and clean with Pampers Fresh & Clean Baby Wipes. "
            "Convenient for everyday baby care, gentle cleaning and quick clean-ups."
        ),
        "features": [
            "52 baby wipes per pack.",
            "0% alcohol, as stated on packaging.",
            "Dermatologically tested, as stated on packaging.",
            "Plant-based wipes, as stated on packaging.",
            "Convenient everyday cleaning.",
            "Easy-to-carry pack.",
        ],
        "full_description": [
            "Make everyday baby care easier with Pampers Fresh & Clean Baby Wipes.",
            "Designed for convenient cleaning, these wipes help keep your baby fresh and clean during everyday activities. The convenient pack makes them suitable for use at home or while travelling.",
        ],
        "specifications": [
            {"label": "Product ID", "value": "PROD-002"},
            {"label": "Brand", "value": "Pampers"},
            {"label": "Product", "value": "Fresh & Clean Baby Wipes"},
            {"label": "Quantity", "value": "52 wipes"},
            {"label": "Alcohol", "value": "0%, as stated on pack"},
            {"label": "Dermatologically tested", "value": "Yes, as stated on pack"},
            {"label": "Wipe material", "value": "Plant-based, as stated on pack"},
        ],
        "keywords": (
            "PROD-002, Pampers Baby Wipes, Pampers Fresh and Clean, Baby Wet Wipes, 52 Baby Wipes, "
            "Baby Cleaning Wipes, Baby Care Essentials"
        ),
    },
    {
        "id": "elastoplast-water-resistant-plasters",
        "product_code": "PROD-003",
        "name": "Elastoplast Water Resistant Plasters – 40 Pack",
        "brand": "Elastoplast",
        "category_id": "health-care",
        "category_path": "Health & Personal Care → First Aid → Plasters & Bandages",
        "product_type": "Water Resistant Adhesive Plasters",
        "pack_size": "40 Pack",
        "image": _product_url("Elastoplast Water-Resistant Plasters Package.png"),
        "price": 249,
        "original_price": 299,
        "rating": 4.7,
        "offer_active": 1,
        "featured": 1,
        "description": (
            "Protect minor cuts and grazes with Elastoplast Water Resistant Plasters. "
            "Designed to repel water and dirt while providing strong adhesion for everyday wound protection."
        ),
        "features": [
            "Pack contains 40 plasters.",
            "Water-resistant design.",
            "Helps repel water and dirt.",
            "Strong adhesion.",
            "Bacterial Shield technology as shown on packaging.",
            "Suitable for everyday first-aid use.",
        ],
        "full_description": [
            "Be prepared for minor everyday injuries with Elastoplast Water Resistant Plasters.",
            "Designed to help protect minor cuts and grazes, these adhesive plasters repel water and dirt while providing reliable adhesion.",
            "The convenient 40-piece pack is a useful addition to your home first-aid kit.",
        ],
        "specifications": [
            {"label": "Product ID", "value": "PROD-003"},
            {"label": "Brand", "value": "Elastoplast"},
            {"label": "Product", "value": "Water Resistant Plasters"},
            {"label": "Quantity", "value": "40 pieces"},
            {"label": "Type", "value": "Water Resistant Adhesive Plasters"},
            {"label": "Main feature", "value": "Water resistance"},
            {"label": "Packaging", "value": "Retail box"},
        ],
        "keywords": (
            "PROD-003, Elastoplast Plasters, Water Resistant Plasters, First Aid Plasters, Waterproof Bandages, "
            "Adhesive Wound Plasters, 40 Plasters Pack, First Aid Essentials"
        ),
    },
    {
        "id": "another-thing-transparent-hair-claws",
        "product_code": "PROD-004",
        "name": "Transparent Hair Claw Clips – 3 Pack",
        "brand": "& Another Thing",
        "category_id": "beauty",
        "category_path": "Beauty & Personal Care → Hair Accessories → Claw Clips",
        "product_type": "Hair Claw Clips",
        "pack_size": "3 Pieces",
        "colour": "Transparent / Clear",
        "image": _product_url("Clear Hair Claws 3-Pack.png"),
        "price": 299,
        "original_price": None,
        "rating": 4.5,
        "offer_active": 0,
        "featured": 1,
        "description": (
            "Style your hair effortlessly with this set of 3 transparent hair claw clips. "
            "Designed for convenient everyday hairstyling, these versatile accessories are suitable for different hairstyles and occasions."
        ),
        "features": [
            "Pack of 3 hair claw clips.",
            "Transparent clear design.",
            "Strong spring-clip mechanism.",
            "Easy to use and remove.",
            "Suitable for everyday hairstyling.",
            "Versatile styling accessory.",
        ],
        "full_description": [
            "Complete your everyday hairstyle with & Another Thing Transparent Hair Claw Clips.",
            "This convenient three-piece set features clear transparent clips with a practical spring mechanism to help hold your hair in place.",
            "Perfect for casual hairstyles, everyday use and quick hair styling at home or on the go.",
        ],
        "specifications": [
            {"label": "Product ID", "value": "PROD-004"},
            {"label": "Brand", "value": "& Another Thing"},
            {"label": "Product", "value": "Hair Claw Clips"},
            {"label": "Quantity", "value": "3 pieces"},
            {"label": "Colour", "value": "Transparent"},
            {"label": "Material", "value": "Plastic"},
            {"label": "Closure", "value": "Spring mechanism"},
        ],
        "keywords": (
            "PROD-004, Transparent Hair Claw Clips, Clear Hair Clips, Hair Accessories, Women's Hair Clips, "
            "3 Pack Hair Claws, Fashion Hair Accessories, Everyday Hair Styling"
        ),
    },
    {
        "id": "another-thing-thick-bobbles",
        "product_code": "PROD-005",
        "name": "Thick Bobbles – 15 Pack",
        "brand": "& Another Thing",
        "category_id": "beauty",
        "category_path": "Beauty & Personal Care → Hair Accessories → Hair Ties",
        "product_type": "Thick Hair Bobbles / Hair Ties",
        "pack_size": "15 Pieces",
        "colour": "Beige / Neutral",
        "image": _product_url("Thick Bobbles Hair Accessory Pack.png"),
        "price": 229,
        "original_price": None,
        "rating": 4.4,
        "offer_active": 0,
        "featured": 0,
        "description": (
            "Keep your hair neatly styled with & Another Thing Thick Bobbles. "
            "This convenient 15-piece set features neutral beige hair ties suitable for everyday hairstyling."
        ),
        "features": [
            "Pack contains 15 hair bobbles.",
            "Neutral beige colour.",
            "Thick fabric-covered design.",
            "Stretchable hair ties.",
            "Suitable for everyday hairstyles.",
            "Convenient multi-pack.",
        ],
        "full_description": [
            "Make everyday hairstyling simple with & Another Thing Thick Bobbles.",
            "These practical beige hair ties are designed to help secure your hair comfortably while creating ponytails, buns and other everyday hairstyles.",
            "The 15-piece pack provides convenient options for daily use at home, work, school or while travelling.",
        ],
        "specifications": [
            {"label": "Product ID", "value": "PROD-005"},
            {"label": "Brand", "value": "& Another Thing"},
            {"label": "Product", "value": "Thick Bobbles"},
            {"label": "Quantity", "value": "15 pieces"},
            {"label": "Colour", "value": "Beige"},
            {"label": "Style", "value": "Thick Hair Bobbles / Hair Ties"},
            {"label": "Material", "value": "Fabric-covered elastic"},
        ],
        "keywords": (
            "PROD-005, Thick Hair Bobbles, Beige Hair Ties, Hair Elastics, Women's Hair Accessories, "
            "15 Pack Hair Ties, Thick Ponytail Holders, Everyday Hair Accessories"
        ),
    },
    {
        "id": "head-and-shoulders-itchy-scalp",
        "product_code": "PROD-006",
        "name": "Head & Shoulders Itchy Scalp Anti-Dandruff Shampoo",
        "brand": "Head & Shoulders",
        "category_id": "beauty",
        "category_path": "Beauty & Personal Care → Hair Care → Shampoo",
        "product_type": "Anti-Dandruff Shampoo",
        "variant": "Itchy Scalp",
        "image": _product_url("Head & Shoulders Itchy Scalp Shampoo.png"),
        "price": 399,
        "original_price": 479,
        "rating": 4.7,
        "offer_active": 1,
        "featured": 1,
        "description": (
            "Take care of your scalp with Head & Shoulders Itchy Scalp Anti-Dandruff Shampoo. "
            "Specially formulated for itchy scalp associated with dandruff, helping you maintain clean and fresh-feeling hair."
        ),
        "features": [
            "Anti-dandruff shampoo.",
            "Itchy scalp variant.",
            "Helps address dandruff-related scalp itching.",
            "Up to 100% dandruff protection claim as stated on packaging.",
            "Clinically proven claim as stated on packaging.",
            "Dermatologically tested, as stated on packaging.",
        ],
        "full_description": [
            "Keep your hair and scalp feeling fresh with Head & Shoulders Itchy Scalp Anti-Dandruff Shampoo.",
            "Designed for scalp care, this shampoo helps address dandruff and associated itching while cleansing your hair.",
            "Its convenient bottle makes it suitable for regular hair-care routines.",
        ],
        "specifications": [
            {"label": "Product ID", "value": "PROD-006"},
            {"label": "Brand", "value": "Head & Shoulders"},
            {"label": "Product", "value": "Anti-Dandruff Shampoo"},
            {"label": "Variant", "value": "Itchy Scalp"},
            {"label": "Form", "value": "Liquid shampoo"},
            {"label": "Packaging", "value": "Bottle"},
            {"label": "Hair concern", "value": "Dandruff and associated scalp itching"},
        ],
        "keywords": (
            "PROD-006, Head and Shoulders Shampoo, Itchy Scalp Shampoo, Anti Dandruff Shampoo, "
            "Head & Shoulders Itchy Scalp, Dandruff Hair Care, Scalp Care Shampoo"
        ),
    },
    {
        "id": "cadbury-brunch-crunchy-peanuts",
        "product_code": "PROD-007",
        "name": "Cadbury Brunch Crunchy Peanuts Cereal Bars – 4 Pack",
        "brand": "Cadbury",
        "category_id": "food",
        "category_path": "Food & Beverages → Snacks → Cereal Bars",
        "product_type": "Peanut Cereal Bars",
        "flavour": "Crunchy Peanuts",
        "pack_size": "4 Bars",
        "image": _product_url("Cadbury Brunch Crunchy Peanut Bars.png"),
        "price": 279,
        "original_price": None,
        "rating": 4.8,
        "offer_active": 0,
        "featured": 1,
        "description": (
            "Enjoy a delicious crunchy snack with Cadbury Brunch Crunchy Peanuts Cereal Bars. "
            "Packed with a satisfying peanut crunch, these convenient snack bars are ideal for enjoying at home, work or on the go."
        ),
        "features": [
            "Pack contains 4 cereal bars.",
            "Crunchy peanut flavour.",
            "Convenient individually portioned snacks.",
            "125 kcal per bar, as shown on packaging.",
            "Easy-to-carry snack pack.",
        ],
        "full_description": [
            "Enjoy a crunchy and satisfying snack with Cadbury Brunch Crunchy Peanuts Cereal Bars.",
            "Combining a crunchy cereal texture with delicious peanut flavour, these snack bars are convenient for busy days, lunch breaks and on-the-go enjoyment.",
            "Each pack contains four bars, making it easy to enjoy a convenient snack whenever you need one.",
        ],
        "specifications": [
            {"label": "Product ID", "value": "PROD-007"},
            {"label": "Brand", "value": "Cadbury"},
            {"label": "Product", "value": "Brunch Cereal Bars"},
            {"label": "Variant", "value": "Crunchy Peanuts"},
            {"label": "Quantity", "value": "4 bars"},
            {"label": "Calories", "value": "125 kcal per bar, as stated on packaging"},
            {"label": "Food type", "value": "Peanut Cereal Bars"},
            {"label": "Allergen information", "value": "Contains peanuts; check packaging for full allergen declaration"},
        ],
        "keywords": (
            "PROD-007, Cadbury Brunch, Cadbury Cereal Bars, Crunchy Peanut Bars, Peanut Snack Bars, "
            "Cereal Bars 4 Pack, Cadbury Brunch Peanuts, On The Go Snacks"
        ),
    },
    {
        "id": "bacofoil-non-stick-baking-paper",
        "product_code": "PROD-008",
        "name": "Bacofoil Non-Stick Baking Paper – 10 Metre Roll",
        "brand": "Bacofoil",
        "category_id": "home-kitchen",
        "category_path": "Home & Kitchen → Kitchen Essentials → Baking Accessories",
        "product_type": "Non-Stick Baking Paper",
        "pack_size": "10 Metres",
        "image": _product_url("Bacofoil Non-Stick Baking Paper Box.png"),
        "price": 319,
        "original_price": None,
        "rating": 4.6,
        "offer_active": 0,
        "featured": 0,
        "description": (
            "Make baking and cooking easier with Bacofoil Non-Stick Baking Paper. "
            "Designed with a non-stick surface to help prevent food from sticking, making baking, cooking and food preparation more convenient."
        ),
        "features": [
            "10-metre baking paper roll.",
            "Non-stick baking surface.",
            "Helps prevent food from sticking.",
            "Convenient for everyday baking.",
            "Suitable for baking trays and food preparation.",
            "Easy to cut to the required length.",
        ],
        "full_description": [
            "Enjoy hassle-free baking with Bacofoil Non-Stick Baking Paper.",
            "Designed to help prevent food from sticking to baking trays, this convenient baking paper roll makes preparing cakes, cookies, pastries and other baked treats easier.",
            "The 10-metre roll allows you to cut the paper to the required size for different baking needs.",
            "A useful addition to every kitchen, whether you are baking at home or preparing everyday meals.",
        ],
        "specifications": [
            {"label": "Product ID", "value": "PROD-008"},
            {"label": "Brand", "value": "Bacofoil"},
            {"label": "Product", "value": "Non-Stick Baking Paper"},
            {"label": "Length", "value": "10 metres"},
            {"label": "Type", "value": "Baking paper roll"},
            {"label": "Feature", "value": "Non-stick surface"},
            {"label": "Packaging", "value": "Retail carton"},
            {"label": "Colour", "value": "Natural baking paper"},
        ],
        "keywords": (
            "PROD-008, Bacofoil Baking Paper, Non Stick Baking Paper, Baking Paper Roll, 10 Metre Baking Paper, "
            "Kitchen Baking Essentials, Oven Baking Paper, Non Stick Kitchen Paper"
        ),
    },
    {
        "id": "andrex-complete-clean-toilet-rolls",
        "product_code": "PROD-009",
        "name": "Andrex Complete Clean Toilet Rolls – 4 Pack",
        "brand": "Andrex",
        "category_id": "home-kitchen",
        "category_path": "Home & Household → Paper Products → Toilet Tissue",
        "product_type": "Toilet Tissue Rolls",
        "pack_size": "4 Rolls",
        "image": _product_url("Andrex Complete Clean Toilet Rolls (3).png"),
        "price": 289,
        "original_price": 349,
        "rating": 4.8,
        "offer_active": 1,
        "featured": 1,
        "description": (
            "Enjoy everyday comfort and cleanliness with Andrex Complete Clean Toilet Rolls. "
            "Featuring a unique 3D texture designed to provide softness in every wave, these toilet rolls are ideal for everyday household use."
        ),
        "features": [
            "Pack contains 4 toilet rolls.",
            "Andrex Complete Clean variant.",
            "Unique 3D texture.",
            "Designed for softness in every wave.",
            "Suitable for everyday personal hygiene.",
            "Convenient household pack.",
        ],
        "full_description": [
            "Experience everyday comfort with Andrex Complete Clean Toilet Rolls.",
            "Designed with a unique 3D texture, these toilet rolls offer a soft and comfortable cleaning experience for everyday personal hygiene.",
            "The convenient four-roll pack is ideal for bathrooms, family homes and daily household essentials.",
        ],
        "specifications": [
            {"label": "Product ID", "value": "PROD-009"},
            {"label": "Brand", "value": "Andrex"},
            {"label": "Product", "value": "Complete Clean Toilet Rolls"},
            {"label": "Variant", "value": "Complete Clean"},
            {"label": "Quantity", "value": "4 rolls"},
            {"label": "Texture", "value": "3D textured tissue"},
            {"label": "Product Type", "value": "Toilet Tissue Rolls"},
            {"label": "Usage", "value": "Everyday personal hygiene"},
        ],
        "keywords": (
            "PROD-009, Andrex Toilet Rolls, Andrex Complete Clean, Toilet Paper 4 Pack, Soft Toilet Tissue, "
            "Andrex 3D Texture Rolls, Bathroom Essentials, Toilet Tissue Multipack"
        ),
    },
    {
        "id": "baylis-harding-royale-garden-manicure-set",
        "product_code": "PROD-010",
        "name": "Baylis & Harding Royale Garden Rose, Poppy & Vanilla Manicure Gift Set",
        "brand": "Baylis & Harding",
        "category_id": "beauty",
        "category_path": "Beauty & Personal Care → Hand Care → Gift Sets",
        "product_type": "Manicure & Hand Care Gift Set",
        "fragrance": "Rose, Poppy & Vanilla",
        "image": _product_url("baylis-harding-placeholder.svg"),
        "price": 699,
        "original_price": 849,
        "rating": 4.7,
        "offer_active": 1,
        "featured": 1,
        "description": (
            "Pamper your hands with the Baylis & Harding Royale Garden Rose, Poppy & Vanilla Manicure Gift Set. "
            "Featuring a beautifully floral design and luxurious fragrance, this elegant gift set is perfect for hand care, personal pampering and gifting."
        ),
        "features": [
            "Royale Garden fragrance collection.",
            "Rose, Poppy & Vanilla fragrance.",
            "Includes 50ml hand and nail cream.",
            "Includes 70g hand soak crystals.",
            "Comes with a nail file.",
            "Beautiful floral gift packaging.",
            "Ideal for gifting and personal care.",
        ],
        "full_description": [
            "Enjoy a relaxing hand care experience with the Baylis & Harding Royale Garden Manicure Gift Set.",
            "Inspired by a beautiful floral garden, this luxurious set combines the delicate fragrance of rose, poppy and vanilla with convenient hand care essentials.",
            "The set includes hand and nail cream to help moisturise the hands, hand soak crystals for a relaxing pampering routine and a nail file for nail care.",
            "Presented in elegant floral packaging, this gift set makes a lovely choice for birthdays, celebrations and thoughtful gifting.",
        ],
        "specifications": [
            {"label": "Product ID", "value": "PROD-010"},
            {"label": "Brand", "value": "Baylis & Harding"},
            {"label": "Product", "value": "Royale Garden Manicure Gift Set"},
            {"label": "Fragrance", "value": "Rose, Poppy & Vanilla"},
            {"label": "Hand Cream", "value": "50ml"},
            {"label": "Hand Soak Crystals", "value": "70g"},
            {"label": "Nail File", "value": "Included"},
            {"label": "Product Type", "value": "Manicure & Hand Care Gift Set"},
            {"label": "Packaging", "value": "Decorative gift box"},
        ],
        "keywords": (
            "PROD-010, Baylis and Harding Gift Set, Royale Garden Manicure Set, Rose Poppy Vanilla Hand Cream, "
            "Hand Care Gift Set, Manicure Gift Set, Beauty Gift Box, Floral Hand Care Set"
        ),
    },
    {
        "id": "costa-creamy-cappuccino",
        "product_code": "PROD-011",
        "name": "Costa Coffee Barista Creations Creamy Cappuccino – 6 Sachets",
        "brand": "Costa Coffee",
        "category_id": "food",
        "category_path": "Food & Beverages → Beverages → Instant Coffee",
        "product_type": "Instant Cappuccino Coffee Mix",
        "flavour": "Creamy Cappuccino",
        "pack_size": "6 Sachets",
        "image": _product_url("Costa Creamy Cappuccino Box Product Shot (3).png"),
        "price": 379,
        "original_price": 449,
        "rating": 4.8,
        "offer_active": 1,
        "featured": 1,
        "description": (
            "Enjoy a creamy and delicious cappuccino-style coffee at home with Costa Coffee Barista Creations Creamy Cappuccino. "
            "Conveniently packed in individual sachets, it is perfect for a quick coffee break at home, work or while travelling."
        ),
        "features": [
            "Pack contains 6 coffee sachets.",
            "Creamy cappuccino flavour.",
            "Convenient individual servings.",
            "Quick and easy preparation.",
            "Ideal for home and office coffee breaks.",
            "Costa Coffee Barista Creations range.",
        ],
        "full_description": [
            "Bring the Costa Coffee experience into your everyday coffee routine with Barista Creations Creamy Cappuccino.",
            "This convenient cappuccino coffee mix offers a creamy coffee experience in an easy-to-prepare sachet format.",
            "Simply prepare according to the instructions on the packaging to enjoy a delicious cappuccino-style drink whenever you want a coffee break.",
            "The six-sachet pack is ideal for home, office or travel use.",
        ],
        "specifications": [
            {"label": "Product ID", "value": "PROD-011"},
            {"label": "Brand", "value": "Costa Coffee"},
            {"label": "Product", "value": "Barista Creations Creamy Cappuccino"},
            {"label": "Flavour", "value": "Creamy Cappuccino"},
            {"label": "Quantity", "value": "6 sachets"},
            {"label": "Product Type", "value": "Instant Cappuccino Coffee Mix"},
            {"label": "Preparation", "value": "Follow packaging instructions"},
            {"label": "Packaging", "value": "Retail carton"},
        ],
        "keywords": (
            "PROD-011, Costa Coffee Cappuccino, Costa Barista Creations, Creamy Cappuccino Sachets, "
            "Instant Cappuccino Coffee, Costa Coffee 6 Pack, Cappuccino Mix, Instant Coffee Drinks"
        ),
    },
    {
        "id": "dermav10-salon-fashion-4-5",
        "product_code": "PROD-012",
        "name": "Dermav10 Salon Fashion Permanent Hair Colour – 4.5 Deep Golden Brown",
        "brand": "Dermav10",
        "category_id": "beauty",
        "category_path": "Beauty & Personal Care → Hair Care → Hair Colour",
        "product_type": "Permanent Hair Colour",
        "shade": "4.5 Deep Golden Brown",
        "image": _product_url("Dermav10 Salon Fashion Hair Colour Box.png"),
        "price": 399,
        "original_price": None,
        "rating": 4.5,
        "offer_active": 0,
        "featured": 1,
        "description": (
            "Achieve beautiful, natural-looking hair colour with Dermav10 Salon Fashion Permanent Hair Colour in 4.5 Deep Golden Brown. "
            "Designed to provide long-lasting colour and a silky, soft finish for a salon-inspired hair colouring experience at home."
        ),
        "features": [
            "Permanent hair colour.",
            "Shade 4.5 Deep Golden Brown.",
            "Long-lasting natural-looking colour.",
            "Designed to leave hair feeling silky and soft.",
            "Vegan formula, as stated on packaging.",
            "Salon Fashion hair colour range.",
        ],
        "full_description": [
            "Refresh your hair colour with Dermav10 Salon Fashion Permanent Hair Colour.",
            "The Deep Golden Brown shade is designed to deliver a natural-looking brown colour with a warm golden appearance.",
            "Its salon-inspired colour formula is designed to provide long-lasting colour while helping leave hair feeling soft and silky.",
            "Suitable for those looking to refresh their appearance or achieve a new hair colour at home.",
            "Please follow the package instructions carefully, including allergy alert testing and application guidance, before use.",
        ],
        "specifications": [
            {"label": "Product ID", "value": "PROD-012"},
            {"label": "Brand", "value": "Dermav10"},
            {"label": "Product", "value": "Salon Fashion Hair Colour"},
            {"label": "Shade Number", "value": "4.5"},
            {"label": "Shade Name", "value": "Deep Golden Brown"},
            {"label": "Colour Type", "value": "Permanent Hair Colour"},
            {"label": "Formula", "value": "Vegan, as stated on packaging"},
            {"label": "Hair Care Benefit", "value": "Silky and soft finish claim"},
            {"label": "Product Type", "value": "Permanent Hair Colour"},
        ],
        "keywords": (
            "PROD-012, Dermav10 Hair Colour, Salon Fashion Hair Dye, Deep Golden Brown Hair Colour, "
            "4.5 Hair Colour, Permanent Hair Dye, Vegan Hair Colour, Natural Brown Hair Colour"
        ),
    },
    {
        "id": "lynx-cherry-spritz-body-spray",
        "product_code": "PROD-013",
        "name": "Lynx Fine Fragrance Collection Cherry Spritz Body Spray",
        "brand": "Lynx",
        "category_id": "beauty",
        "category_path": "Beauty & Personal Care → Men's Grooming → Deodorants & Body Sprays",
        "product_type": "Deodorant Body Spray",
        "variant": "Cherry Spritz",
        "image": _product_url("Lynx Cherry Spritz Deodorant Can.png"),
        "price": 329,
        "original_price": 399,
        "rating": 4.6,
        "offer_active": 1,
        "featured": 1,
        "description": (
            "Stay fresh and enjoy a premium fragrance experience with Lynx Fine Fragrance Collection Cherry Spritz Body Spray. "
            "Featuring a fruity and refreshing fragrance, this body spray is ideal for everyday grooming and personal freshness."
        ),
        "features": [
            "Fine Fragrance Collection.",
            "Cherry Spritz fragrance.",
            "Deodorant body spray.",
            "Refreshing fruity fragrance profile.",
            "Aluminium-free formula, as stated on packaging.",
            "Infused with essential oils, as stated on packaging.",
            "Suitable for everyday grooming.",
        ],
        "full_description": [
            "Enhance your everyday grooming routine with Lynx Fine Fragrance Collection Cherry Spritz Body Spray.",
            "This refreshing body spray combines a modern fragrance experience with convenient everyday application.",
            "The Cherry Spritz variant offers a fruity-inspired fragrance profile designed for those who enjoy fresh and distinctive scents.",
            "Its convenient spray format makes it suitable for daily grooming, after showering or whenever you want to refresh your fragrance.",
        ],
        "specifications": [
            {"label": "Product ID", "value": "PROD-013"},
            {"label": "Brand", "value": "Lynx"},
            {"label": "Product", "value": "Fine Fragrance Collection Body Spray"},
            {"label": "Variant", "value": "Cherry Spritz"},
            {"label": "Product Type", "value": "Deodorant Body Spray"},
            {"label": "Fragrance", "value": "Cherry Spritz"},
            {"label": "Formula", "value": "Aluminium-free, as stated on packaging"},
            {"label": "Additional Feature", "value": "Essential oil infusion, as stated on packaging"},
        ],
        "keywords": (
            "PROD-013, Lynx Cherry Spritz, Lynx Body Spray, Lynx Fine Fragrance Collection, Men's Deodorant Spray, "
            "Cherry Fragrance Body Spray, Men's Grooming Products, Fruity Body Spray"
        ),
    },
    {
        "id": "nurofen-express-256mg-caplets",
        "product_code": "PROD-014",
        "name": "Nurofen Express 256mg Ibuprofen Sodium Caplets – 12 Pack",
        "brand": "Nurofen",
        "category_id": "health-care",
        "category_path": "Healthcare → Medicines → Pain Relief",
        "product_type": "Pain Relief Medicine / Caplets",
        "pack_size": "12 Pack",
        "image": _product_url("Nurofen Express Pain Relief Packaging.png"),
        "price": 299,
        "original_price": None,
        "rating": 4.7,
        "offer_active": 0,
        "featured": 1,
        "description": (
            "Fast-acting pain relief caplets containing 256mg ibuprofen sodium. "
            "Designed to target pain fast in a convenient 12-pack retail box."
        ),
        "features": [
            "256mg ibuprofen sodium caplets, as stated on packaging.",
            "Pack contains 12 caplets.",
            "Targets pain fast, as stated on packaging.",
            "Always read the label and patient information leaflet before use.",
        ],
        "full_description": [
            "Nurofen Express 256mg Ibuprofen Sodium Caplets target pain fast.",
            "Supplied in a 12-pack for convenient everyday pain relief. Please follow the dosage instructions and guidance on the packaging.",
        ],
        "specifications": [
            {"label": "Product ID", "value": "PROD-014"},
            {"label": "Brand", "value": "Nurofen"},
            {"label": "Product", "value": "Nurofen Express"},
            {"label": "Active Ingredient", "value": "Ibuprofen Sodium (256mg)"},
            {"label": "Quantity", "value": "12 caplets"},
            {"label": "Product Type", "value": "Pain Relief Medicine / Caplets"},
            {"label": "Packaging", "value": "Retail box"},
        ],
        "keywords": (
            "PROD-014, Nurofen Express, Ibuprofen Sodium, 256mg Caplets, Pain Relief, "
            "12 Pack, Fast Pain Relief"
        ),
    },
]


def _merged_products() -> list:
    """Merge base catalogue entries with any updates from All_Products_Ecommerce_Price_List.xlsx."""
    excel_rows: Dict[str, Dict[str, object]] = load_excel_products()
    merged = []
    for index, base in enumerate(PRODUCTS, start=1):
        item = dict(base)
        code = item.get("product_code")
        excel = excel_rows.get(code) if code else None
        if excel:
            if excel["name"]:
                item["name"] = excel["name"]
            if excel["brand"]:
                item["brand"] = excel["brand"]
            if excel["product_type"]:
                item["product_type"] = excel["product_type"]
            if excel["category_path"]:
                item["category_path"] = excel["category_path"]
                item["category_id"] = map_category_id(str(excel["category_path"]), item["category_id"])
            item["actual_price"] = excel["actual_price"]
            item["selling_price"] = excel["selling_price"]
            if excel["selling_price"] is not None:
                item["price"] = excel["selling_price"]
            if excel["actual_price"] is not None:
                item["original_price"] = excel["actual_price"]
            item["sort_order"] = excel["sort_order"]
        else:
            item["actual_price"] = None
            item["selling_price"] = None
            item["sort_order"] = index
        merged.append(item)
    return merged


def sync_catalogue() -> None:
    """Upsert slides, categories, and products (including Excel price-list updates)."""
    with db_session() as conn:
        for slide in SLIDES:
            conn.execute(
                """
                INSERT INTO slides (id, title, text, cta, to_path, image, full_banner, alt, sort_order)
                VALUES (:id, :title, :text, :cta, :to_path, :image, :full_banner, :alt, :sort_order)
                ON CONFLICT(id) DO UPDATE SET
                    title = excluded.title,
                    text = excluded.text,
                    cta = excluded.cta,
                    to_path = excluded.to_path,
                    image = excluded.image,
                    full_banner = excluded.full_banner,
                    alt = excluded.alt,
                    sort_order = excluded.sort_order
                """,
                slide,
            )

        for category in CATEGORIES:
            conn.execute(
                """
                INSERT INTO categories (id, name, image, sort_order)
                VALUES (:id, :name, :image, :sort_order)
                ON CONFLICT(id) DO UPDATE SET
                    name = excluded.name,
                    image = excluded.image,
                    sort_order = excluded.sort_order
                """,
                category,
            )

        for product in _merged_products():
            conn.execute(
                """
                INSERT INTO products (
                    id, product_code, name, brand, category_id, category_path, product_type,
                    pack_size, variant, fragrance, flavour, colour, shade,
                    image, actual_price, selling_price, price, original_price, rating,
                    offer_active, featured, description, features_json, full_description_json,
                    specifications_json, keywords, sort_order
                ) VALUES (
                    ?, ?, ?, ?, ?, ?, ?,
                    ?, ?, ?, ?, ?, ?,
                    ?, ?, ?, ?, ?, ?,
                    ?, ?, ?, ?, ?,
                    ?, ?, ?
                )
                ON CONFLICT(id) DO UPDATE SET
                    product_code = excluded.product_code,
                    name = excluded.name,
                    brand = excluded.brand,
                    category_id = excluded.category_id,
                    category_path = excluded.category_path,
                    product_type = excluded.product_type,
                    pack_size = excluded.pack_size,
                    variant = excluded.variant,
                    fragrance = excluded.fragrance,
                    flavour = excluded.flavour,
                    colour = excluded.colour,
                    shade = excluded.shade,
                    image = excluded.image,
                    actual_price = excluded.actual_price,
                    selling_price = excluded.selling_price,
                    price = excluded.price,
                    original_price = excluded.original_price,
                    rating = excluded.rating,
                    offer_active = excluded.offer_active,
                    featured = excluded.featured,
                    description = excluded.description,
                    features_json = excluded.features_json,
                    full_description_json = excluded.full_description_json,
                    specifications_json = excluded.specifications_json,
                    keywords = excluded.keywords,
                    sort_order = excluded.sort_order
                """,
                (
                    product["id"],
                    product.get("product_code"),
                    product["name"],
                    product["brand"],
                    product["category_id"],
                    product["category_path"],
                    product["product_type"],
                    product.get("pack_size"),
                    product.get("variant"),
                    product.get("fragrance"),
                    product.get("flavour"),
                    product.get("colour"),
                    product.get("shade"),
                    product["image"],
                    product.get("actual_price"),
                    product.get("selling_price"),
                    product["price"],
                    product.get("original_price"),
                    product.get("rating"),
                    product.get("offer_active", 0),
                    product.get("featured", 0),
                    product["description"],
                    json.dumps(product.get("features", [])),
                    json.dumps(product.get("full_description", [])),
                    json.dumps(product.get("specifications", [])),
                    product.get("keywords", ""),
                    product["sort_order"],
                ),
            )


def seed_if_empty() -> None:
    """Sync catalogue records into SQLite on startup."""
    sync_catalogue()
