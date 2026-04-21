"""
SmartPrice KW - Price Comparison Website
Kuwait Co-op Stores Price Comparison
Ahmad Alsaleem (2192116867) & Omar Sifan (2201126411)
ISC 499 Capstone Project - Spring 2025/2026
"""

from flask import Flask, render_template, jsonify, request, send_from_directory
import json, random, os
from datetime import datetime, timedelta

app = Flask(__name__)

# ─── Stores ───
STORES = [
    {"id": 1, "name": "Mishref Co-op", "name_ar": "جمعية مشرف", "logo": "🏪", "color": "#0D9488"},
    {"id": 2, "name": "Salmiya Co-op", "name_ar": "جمعية السالمية", "logo": "🏬", "color": "#7C3AED"},
    {"id": 3, "name": "Jabriya Co-op", "name_ar": "جمعية الجابرية", "logo": "🛒", "color": "#DB2777"},
    {"id": 4, "name": "Rumaithiya Co-op", "name_ar": "جمعية الرميثية", "logo": "🏠", "color": "#EA580C"},
    {"id": 5, "name": "Hawalli Co-op", "name_ar": "جمعية حولي", "logo": "🛍️", "color": "#2563EB"},
    {"id": 6, "name": "Bayan Co-op", "name_ar": "جمعية بيان", "logo": "🏢", "color": "#059669"},
    {"id": 7, "name": "Kaifan Co-op", "name_ar": "جمعية كيفان", "logo": "🏗️", "color": "#B45309"},
    {"id": 8, "name": "Adailiya Co-op", "name_ar": "جمعية العديلية", "logo": "🏘️", "color": "#6D28D9"},
    {"id": 9, "name": "Fahaheel Co-op", "name_ar": "جمعية الفحيحيل", "logo": "🏛️", "color": "#0891B2"},
    {"id": 10, "name": "Sabah Al Salem Co-op", "name_ar": "جمعية صباح السالم", "logo": "🏗️", "color": "#BE185D"},
]

# ─── Categories ───
CATEGORIES = [
    {"id": "dairy", "name": "Dairy & Eggs", "name_ar": "ألبان وبيض", "icon": "🥛"},
    {"id": "beverages", "name": "Beverages", "name_ar": "مشروبات", "icon": "🧃"},
    {"id": "snacks", "name": "Snacks & Sweets", "name_ar": "وجبات خفيفة وحلويات", "icon": "🍪"},
    {"id": "cleaning", "name": "Cleaning Supplies", "name_ar": "منظفات", "icon": "🧹"},
    {"id": "personal", "name": "Personal Care", "name_ar": "عناية شخصية", "icon": "🧴"},
    {"id": "frozen", "name": "Frozen Food", "name_ar": "مجمدات", "icon": "🧊"},
    {"id": "bakery", "name": "Bakery & Bread", "name_ar": "مخبوزات وخبز", "icon": "🍞"},
    {"id": "meat", "name": "Meat & Poultry", "name_ar": "لحوم ودواجن", "icon": "🥩"},
    {"id": "rice", "name": "Rice, Pasta & Grains", "name_ar": "أرز ومعكرونة وحبوب", "icon": "🍚"},
    {"id": "canned", "name": "Canned & Jarred", "name_ar": "معلبات وأغذية محفوظة", "icon": "🥫"},
    {"id": "baby", "name": "Baby Products", "name_ar": "منتجات أطفال", "icon": "🍼"},
    {"id": "oil", "name": "Oils, Ghee & Sauces", "name_ar": "زيوت وسمن وصلصات", "icon": "🫒"},
    {"id": "fruits", "name": "Fruits & Vegetables", "name_ar": "فواكه وخضروات", "icon": "🥬"},
    {"id": "spices", "name": "Spices & Seasonings", "name_ar": "بهارات وتوابل", "icon": "🌶️"},
]

# ─── Products (150+) ───
# This data simulates what our scraper collects from co-op websites
RAW_PRODUCTS = [
    # DAIRY & EGGS (20)
    (1,"KDD Full Cream Milk 1L","حليب كي دي دي كامل الدسم 1 لتر","KDD","dairy","🥛",0.340),
    (2,"Almarai Fresh Milk Low Fat 1L","حليب المراعي قليل الدسم 1 لتر","Almarai","dairy","🥛",0.385),
    (3,"Nadec Yoghurt Full Fat 2kg","زبادي نادك كامل الدسم 2 كجم","Nadec","dairy","🥣",1.150),
    (4,"Lurpak Butter Unsalted 200g","زبدة لورباك غير مملحة 200 جرام","Lurpak","dairy","🧈",0.825),
    (5,"Puck Cream Cheese Jar 500g","جبنة بوك كريمية 500 جرام","Puck","dairy","🧀",1.250),
    (6,"KDD Laban Up 200ml x6","لبن أب كي دي دي 200مل×6","KDD","dairy","🥛",0.600),
    (7,"President Feta Cheese 200g","جبنة بريزيدنت فيتا 200 جرام","President","dairy","🧀",0.750),
    (8,"Almarai Halloumi Cheese 225g","جبنة حلوم المراعي 225 جرام","Almarai","dairy","🧀",0.950),
    (9,"KDD Chocolate Milk 250ml x6","حليب شوكولاتة كي دي دي 250مل×6","KDD","dairy","🥛",0.750),
    (10,"Philadelphia Cream Cheese 200g","جبنة فيلادلفيا كريمية 200 جرام","Philadelphia","dairy","🧀",0.850),
    (11,"Almarai Eggs Large 30pcs","بيض المراعي كبير 30 حبة","Almarai","dairy","🥚",1.450),
    (12,"Kiri Cheese Squares 12pcs","جبنة كيري مربعات 12 قطعة","Kiri","dairy","🧀",0.750),
    (13,"KDD Whipping Cream 250ml","كريمة خفق كي دي دي 250 مل","KDD","dairy","🥛",0.550),
    (14,"Lacnor Ayran 200ml x6","عيران لاكنور 200 مل×6","Lacnor","dairy","🥛",0.500),
    (15,"Panda Cheddar Cheese 400g","جبنة بندة شيدر 400 جرام","Panda","dairy","🧀",1.100),
    (16,"Rainbow Evaporated Milk 410g","حليب مبخر رينبو 410 جرام","Rainbow","dairy","🥛",0.350),
    (17,"Nido Powder Milk 900g","حليب بودرة نيدو 900 جرام","Nido","dairy","🥛",3.200),
    (18,"Almarai Mozzarella 200g","جبنة موزاريلا المراعي 200 جرام","Almarai","dairy","🧀",0.700),
    (19,"Baladna Greek Yoghurt 400g","زبادي يوناني بلدنا 400 جرام","Baladna","dairy","🥣",0.850),
    (20,"KDD Ice Cream Vanilla 1L","آيس كريم كي دي دي فانيلا 1 لتر","KDD","dairy","🍦",1.500),
    # BEVERAGES (20)
    (21,"Almarai Orange Juice 1.5L","عصير المراعي برتقال 1.5 لتر","Almarai","beverages","🍊",0.890),
    (22,"Nescafe Gold 200g","نسكافيه جولد 200 جرام","Nescafe","beverages","☕",3.650),
    (23,"Vimto Cordial 710ml","فيمتو مركز 710 مل","Vimto","beverages","🍇",1.425),
    (24,"Lipton Yellow Label Tea 200 bags","شاي ليبتون العلامة الصفراء 200 كيس","Lipton","beverages","🍵",2.100),
    (25,"Aquafina Water 1.5L x6","مياه أكوافينا 1.5 لتر×6","Aquafina","beverages","💧",0.550),
    (26,"Tang Orange 2.5kg","تانج برتقال 2.5 كجم","Tang","beverages","🍊",2.400),
    (27,"Red Bull Energy 250ml x4","ريد بول طاقة 250مل×4","Red Bull","beverages","🥤",1.800),
    (28,"Coca Cola 330ml x24","كوكا كولا 330مل×24","Coca Cola","beverages","🥤",2.750),
    (29,"Pepsi 330ml x24","بيبسي 330مل×24","Pepsi","beverages","🥤",2.650),
    (30,"Sprite 330ml x24","سبرايت 330مل×24","Sprite","beverages","🥤",2.700),
    (31,"Al Safi Apple Juice 1L","عصير الصافي تفاح 1 لتر","Al Safi","beverages","🍎",0.650),
    (32,"Nescafe Classic 200g","نسكافيه كلاسيك 200 جرام","Nescafe","beverages","☕",2.800),
    (33,"Lipton Green Tea 100 bags","شاي ليبتون أخضر 100 كيس","Lipton","beverages","🍵",1.550),
    (34,"Rani Float Mango 240ml x6","راني فلوت مانجو 240مل×6","Rani","beverages","🥭",0.950),
    (35,"Mai Dubai Water 1.5L x12","مياه ماي دبي 1.5 لتر×12","Mai Dubai","beverages","💧",1.100),
    (36,"7Up 330ml x24","سفن أب 330مل×24","7Up","beverages","🥤",2.650),
    (37,"Nescafe 3in1 Classic 20 sticks","نسكافيه 3 في 1 كلاسيك 20 ظرف","Nescafe","beverages","☕",1.250),
    (38,"Starbucks Frappuccino 250ml","ستاربكس فرابتشينو 250 مل","Starbucks","beverages","☕",0.750),
    (39,"Ahmad Tea Earl Grey 100 bags","شاي أحمد إيرل جراي 100 كيس","Ahmad Tea","beverages","🍵",1.800),
    (40,"Barbican Malt Beverage Peach 330ml x6","بربيكان شراب شعير خوخ 330مل×6","Barbican","beverages","🍑",1.200),
    # SNACKS & SWEETS (18)
    (41,"Pringles Original 165g","برينجلز أوريجينال 165 جرام","Pringles","snacks","🥔",0.725),
    (42,"Lay's Salt 170g","ليز ملح 170 جرام","Lay's","snacks","🥔",0.475),
    (43,"Doritos Nacho Cheese 180g","دوريتوس ناتشو تشيز 180 جرام","Doritos","snacks","🌮",0.550),
    (44,"Oreo Original 274g","أوريو أوريجينال 274 جرام","Oreo","snacks","🍪",0.650),
    (45,"KitKat Chunky x4","كيت كات تشنكي ×4","KitKat","snacks","🍫",0.800),
    (46,"Nutella Spread 750g","نوتيلا سبريد 750 جرام","Nutella","snacks","🫙",2.900),
    (47,"Galaxy Chocolate 90g","جالكسي شوكولاتة 90 جرام","Galaxy","snacks","🍫",0.300),
    (48,"Cheetos Crunchy 205g","شيتوس كرنشي 205 جرام","Cheetos","snacks","🧀",0.550),
    (49,"Snickers Bar 50g x6","سنيكرز 50 جرام×6","Snickers","snacks","🍫",0.950),
    (50,"Twix Bar 50g x5","تويكس 50 جرام×5","Twix","snacks","🍫",0.900),
    (51,"Digestive Biscuits 400g","بسكويت دايجستف 400 جرام","McVitie's","snacks","🍪",0.600),
    (52,"Tuc Crackers 100g","مقرمشات تك 100 جرام","Tuc","snacks","🍘",0.350),
    (53,"Loacker Wafer 175g","لواكر ويفر 175 جرام","Loacker","snacks","🍫",0.700),
    (54,"M&M's Peanut 200g","إم آند إمز فول سوداني 200 جرام","M&M's","snacks","🍬",1.100),
    (55,"Haribo Goldbears 160g","هاريبو الدب الذهبي 160 جرام","Haribo","snacks","🍬",0.500),
    (56,"Cadbury Dairy Milk 200g","كادبوري ديري ميلك 200 جرام","Cadbury","snacks","🍫",1.050),
    (57,"Mars Bar 51g x6","مارس 51 جرام×6","Mars","snacks","🍫",0.950),
    (58,"Bounty Coconut 57g x5","باونتي جوز الهند 57 جرام×5","Bounty","snacks","🍫",0.900),
    # CLEANING (15)
    (59,"Fairy Dish Wash Original 1L","فيري غسيل أطباق 1 لتر","Fairy","cleaning","🍋",0.625),
    (60,"Persil Power Gel 3L","برسيل باور جل 3 لتر","Persil","cleaning","🧺",3.200),
    (61,"Dettol Antiseptic 750ml","ديتول مطهر 750 مل","Dettol","cleaning","🧴",1.450),
    (62,"Clorox Bleach 3.78L","كلوركس مبيض 3.78 لتر","Clorox","cleaning","🫧",1.100),
    (63,"Finish Dishwasher Tabs 42pcs","فينيش أقراص غسالة صحون 42","Finish","cleaning","💊",4.200),
    (64,"Fine Tissue 200 sheets x10","مناديل فاين 200 ورقة×10","Fine","cleaning","🧻",2.750),
    (65,"Tide Powder Detergent 3kg","تايد مسحوق غسيل 3 كجم","Tide","cleaning","🧺",2.450),
    (66,"Comfort Fabric Softener 2L","كمفورت منعم أقمشة 2 لتر","Comfort","cleaning","🌸",1.350),
    (67,"Mr Muscle Kitchen Cleaner 750ml","مستر ماسل منظف مطبخ 750 مل","Mr Muscle","cleaning","🧹",0.950),
    (68,"Harpic Toilet Cleaner 750ml","هاربيك منظف حمام 750 مل","Harpic","cleaning","🚽",0.800),
    (69,"Babyganics Wipes 100pcs","مناديل بيبي جانيكس 100 منديل","Babyganics","cleaning","🧻",1.200),
    (70,"Ajax Floor Cleaner 3L","اجاكس منظف أرضيات 3 لتر","Ajax","cleaning","🧹",1.500),
    (71,"Domestos Bleach 750ml","دوميستوس مبيض 750 مل","Domestos","cleaning","🫧",0.650),
    (72,"Vanish Stain Remover 450g","فانيش مزيل بقع 450 جرام","Vanish","cleaning","🧺",1.750),
    (73,"Scotch Brite Sponge 3pcs","اسكوتش برايت اسفنجة 3 قطع","Scotch Brite","cleaning","🧽",0.400),
    # PERSONAL CARE (14)
    (74,"Dove Shampoo 400ml","شامبو دوف 400 مل","Dove","personal","🧴",1.200),
    (75,"Colgate Toothpaste Max Fresh 125ml","معجون كولجيت ماكس فريش 125 مل","Colgate","personal","🪥",0.560),
    (76,"Nivea Body Lotion 400ml","لوشن نيفيا للجسم 400 مل","Nivea","personal","🧴",1.650),
    (77,"Gillette Mach3 Blades x8","شفرات جيليت ماك 3 عدد 8","Gillette","personal","🪒",3.500),
    (78,"Always Ultra Thin Pads 30pcs","فوط أولويز ألترا رفيعة 30 فوطة","Always","personal","📦",1.800),
    (79,"Pantene Shampoo Pro-V 400ml","شامبو بانتين برو في 400 مل","Pantene","personal","🧴",1.300),
    (80,"Head & Shoulders 400ml","هيد آند شولدرز 400 مل","Head & Shoulders","personal","🧴",1.450),
    (81,"Lux Body Wash 500ml","لوكس غسول جسم 500 مل","Lux","personal","🧴",1.100),
    (82,"Oral-B Toothbrush Medium","فرشاة أسنان أورال بي متوسطة","Oral-B","personal","🪥",0.750),
    (83,"Rexona Deodorant 150ml","ريكسونا مزيل عرق 150 مل","Rexona","personal","🧴",0.900),
    (84,"Vaseline Lotion 400ml","فازلين لوشن 400 مل","Vaseline","personal","🧴",1.250),
    (85,"Signal Toothpaste 120ml","معجون سيجنال 120 مل","Signal","personal","🪥",0.480),
    (86,"Dettol Soap 4x120g","صابون ديتول 4×120 جرام","Dettol","personal","🧼",1.100),
    (87,"Sunsilk Shampoo 400ml","شامبو صانسيلك 400 مل","Sunsilk","personal","🧴",1.150),
    # FROZEN (12)
    (88,"Al Kabeer Chicken Nuggets 400g","ناجتس دجاج الكبير 400 جرام","Al Kabeer","frozen","🍗",1.050),
    (89,"McCain French Fries 750g","بطاطس ماكين مقلية 750 جرام","McCain","frozen","🍟",1.300),
    (90,"Sadia Chicken Breast Fillet 2kg","صدور دجاج ساديا 2 كجم","Sadia","frozen","🐔",3.750),
    (91,"Americana Beef Burger 8pcs","برجر لحم أمريكانا 8 قطع","Americana","frozen","🍔",1.900),
    (92,"Baskin Robbins Ice Cream 1L","آيس كريم باسكن روبنز 1 لتر","Baskin Robbins","frozen","🍦",2.800),
    (93,"Sadia Chicken Popcorn 300g","بوب كورن دجاج ساديا 300 جرام","Sadia","frozen","🍗",1.350),
    (94,"Al Kabeer Samosa Vegetable 240g","سمبوسة خضار الكبير 240 جرام","Al Kabeer","frozen","🥟",0.750),
    (95,"Green Isle Mixed Vegetables 900g","خضروات مشكلة جرين آيل 900 جرام","Green Isle","frozen","🥦",0.850),
    (96,"Igloo Fish Fingers 450g","أصابع سمك إجلو 450 جرام","Igloo","frozen","🐟",1.450),
    (97,"Sara Lee Chocolate Cake 283g","كيك شوكولاتة سارة لي 283 جرام","Sara Lee","frozen","🍰",1.600),
    (98,"Al Islami Chicken Tikka 500g","تكا دجاج الإسلامي 500 جرام","Al Islami","frozen","🍗",2.100),
    (99,"McCain Potato Wedges 750g","بطاطس ودجز ماكين 750 جرام","McCain","frozen","🥔",1.400),
    # BAKERY (8)
    (100,"Almarai White Bread Large","خبز أبيض المراعي كبير","Almarai","bakery","🍞",0.275),
    (101,"Almarai Croissant Plain 4pcs","كرواسون المراعي سادة 4 قطع","Almarai","bakery","🥐",0.450),
    (102,"Lusine Sandwich Bread White","خبز لوزين ساندوتش أبيض","Lusine","bakery","🍞",0.350),
    (103,"Samoli Brown Bread","خبز صامولي أسمر","Samoli","bakery","🍞",0.300),
    (104,"Almarai Puff Pastry 400g","باف باستري المراعي 400 جرام","Almarai","bakery","🥐",0.650),
    (105,"Bimbo Tortilla Wraps 8pcs","خبز تورتيلا بيمبو 8 حبات","Bimbo","bakery","🫓",0.550),
    (106,"Americana Sliced Cake","كيك شرائح أمريكانا","Americana","bakery","🍰",0.400),
    (107,"Lusine Burger Buns 6pcs","خبز برجر لوزين 6 حبات","Lusine","bakery","🍔",0.500),
    # MEAT (10)
    (108,"Australian Beef Mince 500g","لحم بقري مفروم أسترالي 500 جرام","Australian","meat","🥩",2.450),
    (109,"Fresh Whole Chicken 1.2kg","دجاجة كاملة طازجة 1.2 كجم","Local","meat","🐓",1.200),
    (110,"Brazilian Lamb Leg 1kg","فخذ خروف برازيلي 1 كجم","Brazilian","meat","🥩",3.800),
    (111,"Tender Chicken Strips 500g","شرائح دجاج تندر 500 جرام","Tender","meat","🍗",1.650),
    (112,"Australian Beef Steak 500g","ستيك بقري أسترالي 500 جرام","Australian","meat","🥩",3.200),
    (113,"Fresh Lamb Chops 500g","ريش خروف طازجة 500 جرام","Local","meat","🥩",3.500),
    (114,"Chicken Wings 1kg","أجنحة دجاج 1 كجم","Local","meat","🍗",1.800),
    (115,"Turkey Breast Sliced 200g","صدر ديك رومي شرائح 200 جرام","Siniora","meat","🥩",1.350),
    (116,"Beef Sausage 340g","سجق بقري 340 جرام","Al Kabeer","meat","🌭",1.100),
    (117,"Mortadella Chicken 200g","مرتديلا دجاج 200 جرام","Siniora","meat","🥩",0.650),
    # RICE, PASTA & GRAINS (10)
    (118,"Abu Kass Basmati Rice 5kg","أرز أبو كاس بسمتي 5 كجم","Abu Kass","rice","🍚",3.200),
    (119,"Al Shalan Egyptian Rice 5kg","أرز الشعلان مصري 5 كجم","Al Shalan","rice","🍚",2.100),
    (120,"Quaker Oats 500g","شوفان كويكر 500 جرام","Quaker","rice","🥣",0.950),
    (121,"Panzani Spaghetti 500g","معكرونة بانزاني سباغيتي 500 جرام","Panzani","rice","🍝",0.450),
    (122,"Barilla Penne 500g","معكرونة باريلا بيني 500 جرام","Barilla","rice","🍝",0.550),
    (123,"Tilda Basmati Rice 2kg","أرز تيلدا بسمتي 2 كجم","Tilda","rice","🍚",1.800),
    (124,"Indomie Noodles Chicken 5pack","إندومي نودلز دجاج 5 أكياس","Indomie","rice","🍜",0.450),
    (125,"Kellogg's Corn Flakes 500g","كورن فليكس كيلوجز 500 جرام","Kellogg's","rice","🥣",1.450),
    (126,"Al Alali Macaroni 400g","معكرونة العلالي 400 جرام","Al Alali","rice","🍝",0.350),
    (127,"Uncle Ben's Rice 1kg","أرز أنكل بنز 1 كجم","Uncle Ben's","rice","🍚",1.100),
    # CANNED & JARRED (12)
    (128,"California Garden Foul 400g","فول كاليفورنيا غاردن 400 جرام","California Garden","canned","🥫",0.350),
    (129,"Goody Tuna Light 185g","تونة جودي لايت 185 جرام","Goody","canned","🐟",0.650),
    (130,"Heinz Baked Beans 415g","فاصوليا هاينز 415 جرام","Heinz","canned","🥫",0.550),
    (131,"Al Alali Tomato Paste 200g","معجون طماطم العلالي 200 جرام","Al Alali","canned","🍅",0.280),
    (132,"Del Monte Sweet Corn 340g","ذرة حلوة دل مونتي 340 جرام","Del Monte","canned","🌽",0.500),
    (133,"Green Giant Mushrooms 184g","فطر جرين جاينت 184 جرام","Green Giant","canned","🍄",0.650),
    (134,"Luna Tuna in Oil 160g","تونة لونا بالزيت 160 جرام","Luna","canned","🐟",0.550),
    (135,"Kraft Cheddar Cheese Spread 240g","جبنة كرافت شيدر سبريد 240 جرام","Kraft","canned","🧀",0.750),
    (136,"Al Alali Chickpeas 400g","حمص العلالي 400 جرام","Al Alali","canned","🥫",0.380),
    (137,"Heinz Ketchup 570g","كاتشب هاينز 570 جرام","Heinz","canned","🍅",0.950),
    (138,"American Garden Mayonnaise 473ml","مايونيز أمريكان جاردن 473 مل","American Garden","canned","🥫",0.850),
    (139,"Nutella Go 48g","نوتيلا قو 48 جرام","Nutella","canned","🫙",0.350),
    # BABY (8)
    (140,"Pampers Baby Dry Size 4 x58","بامبرز بيبي دراي مقاس 4 عدد 58","Pampers","baby","🧒",4.500),
    (141,"S-26 Gold Stage 1 900g","اس 26 جولد المرحلة الأولى 900 جرام","S-26","baby","🍼",5.200),
    (142,"Cerelac Wheat with Milk 400g","سيريلاك قمح بالحليب 400 جرام","Cerelac","baby","🥣",1.650),
    (143,"Huggies Ultra Comfort Size 4 x64","هاجيز ألترا كمفورت مقاس 4 عدد 64","Huggies","baby","🧒",4.200),
    (144,"Aptamil Stage 2 900g","أبتاميل المرحلة الثانية 900 جرام","Aptamil","baby","🍼",5.500),
    (145,"Johnson's Baby Shampoo 500ml","شامبو جونسون للأطفال 500 مل","Johnson's","baby","🧴",1.250),
    (146,"Pampers Sensitive Wipes 56pcs","مناديل بامبرز حساسة 56 منديل","Pampers","baby","🧻",0.850),
    (147,"Nestle NAN Optipro 1 800g","نستله نان أوبتيبرو 1 - 800 جرام","Nestle","baby","🍼",4.800),
    # OILS, GHEE & SAUCES (10)
    (148,"Afia Corn Oil 1.5L","زيت ذرة عافية 1.5 لتر","Afia","oil","🫒",1.350),
    (149,"Al Arabi Ghee 800g","سمن العربي 800 جرام","Al Arabi","oil","🧈",2.100),
    (150,"Rahaf Extra Virgin Olive Oil 500ml","زيت زيتون رهف بكر ممتاز 500 مل","Rahaf","oil","🫒",2.800),
    (151,"Mazola Sunflower Oil 1.5L","زيت عباد الشمس مازولا 1.5 لتر","Mazola","oil","🫒",1.250),
    (152,"Tabasco Hot Sauce 60ml","صلصة تباسكو حارة 60 مل","Tabasco","oil","🌶️",0.750),
    (153,"Kikkoman Soy Sauce 250ml","صويا صوص كيكومان 250 مل","Kikkoman","oil","🥢",0.850),
    (154,"Al Shifa Honey 500g","عسل الشفاء 500 جرام","Al Shifa","oil","🍯",2.500),
    (155,"Noor Vegetable Oil 1.5L","زيت نباتي نور 1.5 لتر","Noor","oil","🫒",1.150),
    (156,"American Garden BBQ Sauce 510g","صلصة باربيكيو أمريكان جاردن 510 جرام","American Garden","oil","🥫",0.950),
    (157,"Goody Pasta Sauce 411g","صلصة معكرونة جودي 411 جرام","Goody","oil","🍝",0.700),
    # FRUITS & VEGETABLES (8)
    (158,"Fresh Bananas 1kg","موز طازج 1 كجم","Local","fruits","🍌",0.350),
    (159,"Red Apple 1kg","تفاح أحمر 1 كجم","Imported","fruits","🍎",0.750),
    (160,"Cucumber 1kg","خيار 1 كجم","Local","fruits","🥒",0.250),
    (161,"Tomato 1kg","طماطم 1 كجم","Local","fruits","🍅",0.350),
    (162,"Orange 1kg","برتقال 1 كجم","Imported","fruits","🍊",0.600),
    (163,"Potato 1kg","بطاطس 1 كجم","Imported","fruits","🥔",0.300),
    (164,"Onion 1kg","بصل 1 كجم","Local","fruits","🧅",0.250),
    (165,"Watermelon 1pc","بطيخ 1 حبة","Local","fruits","🍉",1.200),
    # SPICES (5)
    (166,"Al Fares Black Pepper 250g","فلفل أسود الفارس 250 جرام","Al Fares","spices","🌶️",1.100),
    (167,"Al Fares Turmeric 250g","كركم الفارس 250 جرام","Al Fares","spices","🌶️",0.850),
    (168,"Maggi Chicken Stock 24 cubes","مرقة دجاج ماجي 24 مكعب","Maggi","spices","🧊",0.750),
    (169,"Al Bayrouty Mixed Spices 250g","بهارات مشكلة البيروتي 250 جرام","Al Bayrouty","spices","🌶️",1.200),
    (170,"Knorr Chicken Seasoning 200g","تتبيلة دجاج كنور 200 جرام","Knorr","spices","🍗",0.650),
]


def gen_prices(base):
    """simulate scraped prices from each store"""
    prices = []
    for store in STORES:
        change = random.uniform(-0.04, 0.16)
        p = round(base + change, 3)
        prices.append({"store_id": store["id"], "price": p})
    return prices


# build product objects
PRODUCTS = []
for raw in RAW_PRODUCTS:
    pid, name, name_ar, brand, cat, icon, base = raw
    prices = gen_prices(base)
    min_p = min(x["price"] for x in prices)
    max_p = max(x["price"] for x in prices)
    cheapest_sid = next(x["store_id"] for x in prices if x["price"] == min_p)
    PRODUCTS.append({
        "id": pid,
        "name": name,
        "name_ar": name_ar,
        "brand": brand,
        "category": cat,
        "icon": icon,
        "prices": prices,
        "min_price": min_p,
        "max_price": max_p,
        "saving": round(max_p - min_p, 3),
        "saving_pct": round(((max_p - min_p) / max_p) * 100, 1) if max_p > min_p else 0,
        "cheapest_store": next(s for s in STORES if s["id"] == cheapest_sid),
    })


# ─── Search ───
def search_products(query, products):
    if not query or not query.strip():
        return products
    q = query.lower().strip()
    words = q.split()
    results = []
    for p in products:
        text = f"{p['name']} {p['name_ar']} {p['brand']} {p['category']}".lower()
        score = 0
        for w in words:
            if w in text:
                score += 10
        if q in text:
            score += 20
        if score > 0:
            results.append((score, p))
    results.sort(key=lambda x: x[0], reverse=True)
    return [r[1] for r in results]


# ─── Routes ───
@app.route("/")
def home():
    lang = request.args.get("lang", "en")
    return render_template("index.html",
        products=PRODUCTS[:12], categories=CATEGORIES, stores=STORES,
        lang=lang, total_products=len(PRODUCTS), total_stores=len(STORES))

@app.route("/search")
def search():
    q = request.args.get("q", "")
    cat = request.args.get("cat", "")
    lang = request.args.get("lang", "en")
    results = search_products(q, PRODUCTS) if q.strip() else PRODUCTS[:]
    if cat:
        results = [p for p in results if p["category"] == cat]
    return render_template("index.html",
        products=results, categories=CATEGORIES, stores=STORES,
        lang=lang, query=q, selected_cat=cat, is_search=True,
        total_products=len(PRODUCTS), total_stores=len(STORES))

@app.route("/product/<int:pid>")
def product(pid):
    lang = request.args.get("lang", "en")
    p = next((x for x in PRODUCTS if x["id"] == pid), None)
    if not p:
        return "Not found", 404
    sorted_prices = sorted(p["prices"], key=lambda x: x["price"])
    rows = []
    for pr in sorted_prices:
        store = next(s for s in STORES if s["id"] == pr["store_id"])
        diff = round(pr["price"] - p["min_price"], 3)
        rows.append({
            "store": store, "price": pr["price"], "diff": diff,
            "diff_pct": round((diff / p["min_price"]) * 100, 1) if diff > 0 else 0,
            "is_cheapest": pr["price"] == p["min_price"],
        })
    cat = next((c for c in CATEGORIES if c["id"] == p["category"]), None)
    return render_template("product.html",
        product=p, price_rows=rows, category=cat, stores=STORES,
        lang=lang, total_products=len(PRODUCTS), total_stores=len(STORES))

@app.route("/api/search")
def api_search():
    q = request.args.get("q", "")
    lang = request.args.get("lang", "en")
    results = search_products(q, PRODUCTS)[:6]
    return jsonify([{
        "id": p["id"],
        "name": p["name_ar"] if lang == "ar" else p["name"],
        "brand": p["brand"], "icon": p["icon"], "min_price": p["min_price"],
    } for p in results])

@app.route("/favicon.ico")
def favicon():
    return send_from_directory("static/img", "favicon.ico")


if __name__ == "__main__":
    print("\n  SmartPrice KW")
    print("  " + "=" * 40)
    print(f"  Products: {len(PRODUCTS)}")
    print(f"  Stores:   {len(STORES)}")
    print(f"  Categories: {len(CATEGORIES)}")
    print("  " + "=" * 40)
    print("  English: http://127.0.0.1:5000")
    print("  Arabic:  http://127.0.0.1:5000/?lang=ar")
    print()
    app.run(debug=True, port=5000)
