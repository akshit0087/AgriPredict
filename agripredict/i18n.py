"""English / Hindi text for the whole app.

Usage:  t("key", lang, **params)   — falls back to English if a Hindi string is missing.
Data values (crop, district, season names) are kept in English internally and only
translated for display, so switching language never changes the user's selections.
"""
from __future__ import annotations

LANGS = {"en": "English", "hi": "हिंदी"}

CROPS = {
    "Rice": {"en": "Rice (Paddy)", "hi": "धान (चावल)"},
    "Maize": {"en": "Maize", "hi": "मक्का"},
    "Arhar": {"en": "Arhar (Pigeon pea)", "hi": "अरहर (तुअर)"},
    "Wheat": {"en": "Wheat", "hi": "गेहूँ"},
    "Potato": {"en": "Potato", "hi": "आलू"},
    "Mustard": {"en": "Mustard", "hi": "सरसों"},
}

DISTRICTS = {
    "Agra": "आगरा", "Bareilly": "बरेली", "Gorakhpur": "गोरखपुर", "Jhansi": "झाँसी",
    "Kanpur Nagar": "कानपुर नगर", "Lucknow": "लखनऊ", "Meerut": "मेरठ",
    "Moradabad": "मुरादाबाद", "Prayagraj": "प्रयागराज", "Varanasi": "वाराणसी",
}

SEASONS = {
    "Kharif": {"en": "Kharif (monsoon, Jun–Oct)", "hi": "खरीफ़ (बरसात, जून–अक्टूबर)"},
    "Rabi": {"en": "Rabi (winter, Nov–Apr)", "hi": "रबी (सर्दी, नवंबर–अप्रैल)"},
}
SEASONS_SHORT = {"Kharif": {"en": "Kharif", "hi": "खरीफ़"}, "Rabi": {"en": "Rabi", "hi": "रबी"}}

MODELS = {
    "Crop-average baseline": {"en": "Crop-average baseline", "hi": "फ़सल-औसत आधार रेखा"},
    "Linear Regression": {"en": "Linear Regression", "hi": "रैखिक प्रतिगमन (Linear Regression)"},
    "Decision Tree": {"en": "Decision Tree", "hi": "निर्णय वृक्ष (Decision Tree)"},
    "Random Forest": {"en": "Random Forest", "hi": "रैंडम फ़ॉरेस्ट (Random Forest)"},
    "Gradient Boosting": {"en": "Gradient Boosting", "hi": "ग्रेडिएंट बूस्टिंग (Gradient Boosting)"},
}

FEATURES = {
    "Rainfall_mm": {"en": "Rainfall", "hi": "वर्षा"},
    "Avg_Temperature_C": {"en": "Temperature", "hi": "तापमान"},
    "Humidity_percent": {"en": "Humidity", "hi": "आर्द्रता"},
    "Area_hectare": {"en": "District crop area", "hi": "ज़िले का फ़सल क्षेत्र"},
    "Year": {"en": "Year (trend)", "hi": "वर्ष (रुझान)"},
    "Crop": {"en": "Crop", "hi": "फ़सल"},
    "District": {"en": "District", "hi": "ज़िला"},
}

TEXT: dict[str, dict[str, str]] = {
    # ---------- shell ----------
    "app_name": {"en": "AgriPredict", "hi": "एग्रीप्रेडिक्ट"},
    "tagline": {"en": "Smart crop advisor for Uttar Pradesh", "hi": "उत्तर प्रदेश के लिए स्मार्ट फ़सल सलाहकार"},
    "language": {"en": "Language", "hi": "भाषा"},
    "menu": {"en": "Menu", "hi": "मेन्यू"},
    "nav_home": {"en": "Home", "hi": "होम"},
    "nav_recommend": {"en": "Crop Recommendation", "hi": "फ़सल सुझाव"},
    "nav_yield": {"en": "Yield & Profit Calculator", "hi": "उपज और मुनाफ़ा कैलकुलेटर"},
    "nav_insights": {"en": "Data Insights", "hi": "डेटा विश्लेषण"},
    "nav_models": {"en": "Model Performance", "hi": "मॉडल प्रदर्शन"},
    "nav_about": {"en": "About & Method", "hi": "परियोजना और विधि"},
    "sidebar_note": {
        "en": "Prototype for learning and planning. Results come from historical sample data, not a guarantee. Check with your local Krishi Vigyan Kendra before big decisions.",
        "hi": "यह सीखने और योजना के लिए एक प्रोटोटाइप है। परिणाम पुराने नमूना डेटा पर आधारित हैं, गारंटी नहीं। बड़े निर्णय से पहले अपने कृषि विज्ञान केंद्र से सलाह लें।"},
    "first_run": {"en": "Training models for the first run (about 10–20 seconds)…",
                  "hi": "पहली बार मॉडल प्रशिक्षित हो रहे हैं (लगभग 10–20 सेकंड)…"},

    # ---------- home ----------
    "hero_title": {"en": "Which crop should I sow this season?", "hi": "इस मौसम में कौन-सी फ़सल बोऊँ?"},
    "hero_sub": {
        "en": "AgriPredict compares the crops of your season using machine-learning yield forecasts, expected market prices, cultivation cost and risk, then explains its choice in plain language.",
        "hi": "एग्रीप्रेडिक्ट मशीन लर्निंग से उपज का अनुमान, संभावित मंडी भाव, खेती की लागत और जोखिम को मिलाकर आपके मौसम की फ़सलों की तुलना करता है, और सरल भाषा में कारण बताता है।"},
    "cta_recommend": {"en": "Get crop recommendation", "hi": "फ़सल सुझाव पाएँ"},
    "cta_yield": {"en": "Calculate yield & profit", "hi": "उपज और मुनाफ़ा निकालें"},
    "kpi_districts": {"en": "Districts", "hi": "ज़िले"},
    "kpi_crops": {"en": "Crops", "hi": "फ़सलें"},
    "kpi_years": {"en": "Years of data", "hi": "वर्षों का डेटा"},
    "kpi_records": {"en": "Clean records", "hi": "साफ़ रिकॉर्ड"},
    "kpi_error": {"en": "Typical yield error", "hi": "औसत उपज त्रुटि"},
    "how_title": {"en": "How it works", "hi": "यह कैसे काम करता है"},
    "how1_t": {"en": "Tell us about your farm", "hi": "अपने खेत की जानकारी दें"},
    "how1_b": {"en": "District, season and land size. Weather is filled in automatically from your district's history, or enter your own forecast.",
               "hi": "ज़िला, मौसम और ज़मीन का आकार। मौसम की जानकारी ज़िले के पुराने आँकड़ों से अपने आप भर जाती है, या आप अपना पूर्वानुमान डालें।"},
    "how2_t": {"en": "We forecast every crop", "hi": "हर फ़सल का अनुमान"},
    "how2_b": {"en": "A trained model predicts yield with a likely range, then converts it into revenue, cost and profit per hectare.",
               "hi": "प्रशिक्षित मॉडल संभावित दायरे के साथ उपज का अनुमान लगाता है, फिर उसे प्रति हेक्टेयर आय, लागत और मुनाफ़े में बदलता है।"},
    "how3_t": {"en": "You get a ranked, explained answer", "hi": "क्रमबद्ध और समझाया हुआ उत्तर"},
    "how3_b": {"en": "Crops are ranked on profit, climate fit and risk, weighted by what matters most to you, with reasons and warnings.",
               "hi": "फ़सलों को मुनाफ़े, जलवायु अनुकूलता और जोखिम पर, आपकी प्राथमिकता के अनुसार, कारणों और चेतावनियों के साथ क्रम में रखा जाता है।"},
    "calendar_title": {"en": "Crop calendar in this dataset", "hi": "इस डेटा में फ़सल कैलेंडर"},
    "new_title": {"en": "What's new in this version", "hi": "इस संस्करण में नया क्या है"},
    "new_items": {
        "en": "Season-aware, profit-based recommendations (potato is no longer suggested in Kharif)|Fixed data cleaning: corrupted rows dropped, season-aware weather filling|Five models compared with repeated cross-validation, a 2024 hold-out test and a baseline|Every forecast shows a likely range, not just one number|Full Hindi and English interface, acre/hectare units, editable prices and costs|Interactive charts, district map, what-if analysis and downloadable reports",
        "hi": "मौसम के अनुसार, मुनाफ़े पर आधारित सुझाव (अब खरीफ़ में आलू का सुझाव नहीं)|डेटा सफ़ाई ठीक की गई: खराब पंक्तियाँ हटाईं, मौसम के अनुसार कमी पूरी की|पाँच मॉडलों की तुलना: बार-बार क्रॉस-वैलिडेशन, 2024 का अलग परीक्षण और आधार रेखा|हर अनुमान के साथ संभावित दायरा, सिर्फ़ एक संख्या नहीं|पूरा हिंदी और अंग्रेज़ी इंटरफ़ेस, एकड़/हेक्टेयर, बदलने योग्य भाव और लागत|इंटरैक्टिव चार्ट, ज़िला नक्शा, 'क्या होगा अगर' विश्लेषण और डाउनलोड रिपोर्ट"},

    # ---------- shared inputs ----------
    "district": {"en": "District", "hi": "ज़िला"},
    "season": {"en": "Season", "hi": "मौसम"},
    "year": {"en": "Sowing year", "hi": "बुवाई वर्ष"},
    "crop": {"en": "Crop", "hi": "फ़सल"},
    "farm_area": {"en": "Your land", "hi": "आपकी ज़मीन"},
    "area_unit": {"en": "Unit", "hi": "इकाई"},
    "unit_ha": {"en": "hectare", "hi": "हेक्टेयर"},
    "unit_acre": {"en": "acre", "hi": "एकड़"},
    "rainfall": {"en": "Season rainfall (mm)", "hi": "मौसम की वर्षा (मिमी)"},
    "temperature": {"en": "Average temperature (°C)", "hi": "औसत तापमान (°C)"},
    "humidity": {"en": "Average humidity (%)", "hi": "औसत आर्द्रता (%)"},
    "weather_mode": {"en": "Weather", "hi": "मौसम की जानकारी"},
    "weather_typical": {"en": "Typical for my district", "hi": "मेरे ज़िले का सामान्य"},
    "weather_custom": {"en": "Enter my own forecast", "hi": "अपना पूर्वानुमान डालें"},
    "weather_typical_note": {"en": "Using the {season} average for {district}", "hi": "{district} का {season} औसत इस्तेमाल हो रहा है"},
    "model": {"en": "Prediction model", "hi": "अनुमान मॉडल"},
    "best_tag": {"en": "best", "hi": "सर्वश्रेष्ठ"},
    "price_input": {"en": "Expected price (₹ per quintal)", "hi": "संभावित भाव (₹ प्रति क्विंटल)"},
    "cost_input": {"en": "Cultivation cost (₹ per hectare)", "hi": "खेती की लागत (₹ प्रति हेक्टेयर)"},

    # ---------- recommendation ----------
    "rec_title": {"en": "Crop recommendation", "hi": "फ़सल सुझाव"},
    "rec_sub": {"en": "Answer three quick questions. Results update instantly when you change anything.",
                "hi": "तीन आसान सवालों के जवाब दें। कुछ भी बदलने पर परिणाम तुरंत बदल जाते हैं।"},
    "q1": {"en": "Where and when?", "hi": "कहाँ और कब?"},
    "q2": {"en": "What weather do you expect?", "hi": "कैसा मौसम रहने की उम्मीद है?"},
    "q3": {"en": "What matters most to you?", "hi": "आपके लिए सबसे ज़रूरी क्या है?"},
    "prio_balanced": {"en": "Balanced", "hi": "संतुलित"},
    "prio_profit": {"en": "Maximum profit", "hi": "अधिकतम मुनाफ़ा"},
    "prio_low_risk": {"en": "Low risk", "hi": "कम जोखिम"},
    "prio_climate": {"en": "Best climate fit", "hi": "सबसे अच्छी जलवायु अनुकूलता"},
    "prio_help": {"en": "Changes how profit, climate fit and safety are weighted in the overall score.",
                  "hi": "कुल स्कोर में मुनाफ़े, जलवायु अनुकूलता और सुरक्षा का भार बदलता है।"},
    "advanced": {"en": "Advanced: edit prices and costs", "hi": "उन्नत: भाव और लागत बदलें"},
    "advanced_note": {
        "en": "Prices are projected from each district's price trend. Costs are rough illustrative defaults, so replace them with your own numbers for a realistic profit estimate.",
        "hi": "भाव हर ज़िले के पुराने रुझान से अनुमानित हैं। लागत सिर्फ़ उदाहरण के लिए अनुमानित है, सही मुनाफ़े के लिए अपनी असली लागत डालें।"},
    "col_crop": {"en": "Crop", "hi": "फ़सल"},
    "col_price": {"en": "Price ₹/quintal", "hi": "भाव ₹/क्विंटल"},
    "col_cost": {"en": "Cost ₹/hectare", "hi": "लागत ₹/हेक्टेयर"},
    "results": {"en": "Your recommendation", "hi": "आपके लिए सुझाव"},
    "top_pick": {"en": "Best choice", "hi": "सबसे अच्छा विकल्प"},
    "rank_n": {"en": "Option {n}", "hi": "विकल्प {n}"},
    "for_farm": {"en": "Profit on your {area}", "hi": "आपकी {area} ज़मीन पर मुनाफ़ा"},
    "profit_ha": {"en": "Profit / hectare", "hi": "मुनाफ़ा / हेक्टेयर"},
    "yield": {"en": "Expected yield", "hi": "संभावित उपज"},
    "yield_range": {"en": "likely {lo}–{hi}", "hi": "संभावित {lo}–{hi}"},
    "t_ha": {"en": "t/ha", "hi": "टन/हे."},
    "q_ha": {"en": "quintal/ha", "hi": "क्विंटल/हे."},
    "suitability": {"en": "Climate fit", "hi": "जलवायु अनुकूलता"},
    "risk": {"en": "Risk", "hi": "जोखिम"},
    "risk_low": {"en": "Low", "hi": "कम"},
    "risk_medium": {"en": "Medium", "hi": "मध्यम"},
    "risk_high": {"en": "High", "hi": "अधिक"},
    "score": {"en": "Overall score", "hi": "कुल स्कोर"},
    "why": {"en": "Why", "hi": "क्यों"},
    "watch_out": {"en": "Watch out", "hi": "ध्यान दें"},
    "bad_year": {"en": "In a bad year (1 in 10)", "hi": "खराब साल में (10 में 1)"},
    "production": {"en": "Total harvest", "hi": "कुल पैदावार"},
    "quintal": {"en": "quintal", "hi": "क्विंटल"},
    "revenue": {"en": "Revenue", "hi": "आमदनी"},
    "cost": {"en": "Cost", "hi": "लागत"},
    "profit": {"en": "Profit", "hi": "मुनाफ़ा"},
    "roi": {"en": "Return on cost", "hi": "लागत पर रिटर्न"},
    "price": {"en": "Price", "hi": "भाव"},
    "compare": {"en": "Compare all options", "hi": "सभी विकल्पों की तुलना"},
    "chart_money": {"en": "Money per hectare", "hi": "प्रति हेक्टेयर पैसा"},
    "chart_balance": {"en": "Strengths at a glance", "hi": "एक नज़र में खूबियाँ"},
    "safety": {"en": "Safety", "hi": "सुरक्षा"},
    "profit_strength": {"en": "Profit", "hi": "मुनाफ़ा"},
    "details_table": {"en": "Detailed table", "hi": "विस्तृत तालिका"},
    "download": {"en": "Download report (CSV)", "hi": "रिपोर्ट डाउनलोड करें (CSV)"},
    "rec_disclaimer": {
        "en": "Ranking uses the {model} model. Yield ranges are 80% ranges from past prediction errors. This is planning support, not a guarantee. Soil, irrigation, seed and pests also matter.",
        "hi": "क्रम {model} मॉडल से बना है। उपज का दायरा पिछले अनुमान-त्रुटियों से निकला 80% दायरा है। यह योजना में मदद है, गारंटी नहीं। मिट्टी, सिंचाई, बीज और कीट भी मायने रखते हैं।"},
    "no_crops": {"en": "No crops found for this season.", "hi": "इस मौसम के लिए कोई फ़सल नहीं मिली।"},
    "lakh": {"en": "lakh", "hi": "लाख"},
    "crore": {"en": "crore", "hi": "करोड़"},

    # reasons & warnings
    "reason_top_profit": {"en": "Highest expected profit this season", "hi": "इस मौसम में सबसे अधिक संभावित मुनाफ़ा"},
    "reason_best_climate": {"en": "Best match to the weather you entered", "hi": "आपके बताए मौसम से सबसे अच्छा मेल"},
    "reason_good_climate": {"en": "Weather is well within this crop's comfort zone", "hi": "मौसम इस फ़सल के अनुकूल दायरे में है"},
    "reason_low_risk": {"en": "Stable yields and prices historically, so low risk", "hi": "पहले उपज और भाव स्थिर रहे, इसलिए जोखिम कम"},
    "reason_above_avg_yield": {"en": "Yield forecast {pct:.0f}% above this district's average", "hi": "उपज अनुमान ज़िले के औसत से {pct:.0f}% अधिक"},
    "reason_high_roi": {"en": "Earns about {pct:.0f}% back on the money invested", "hi": "लगाई गई लागत पर लगभग {pct:.0f}% वापसी"},
    "reason_safe_bad_year": {"en": "Still profitable even in a bad year", "hi": "खराब साल में भी मुनाफ़े में"},
    "reason_fallback": {"en": "A reasonable option for this season", "hi": "इस मौसम के लिए ठीक विकल्प"},
    "warn_low_rain": {"en": "Rainfall is below what this crop usually gets, so plan for irrigation", "hi": "वर्षा इस फ़सल की सामान्य ज़रूरत से कम है, सिंचाई की व्यवस्था रखें"},
    "warn_high_rain": {"en": "Rainfall is unusually high, so ensure field drainage", "hi": "वर्षा सामान्य से बहुत अधिक है, खेत में जल-निकासी रखें"},
    "warn_hot": {"en": "Hotter than usual for this crop, which can cut yield", "hi": "इस फ़सल के लिए सामान्य से अधिक गर्मी, उपज घट सकती है"},
    "warn_cold": {"en": "Colder than usual for this crop", "hi": "इस फ़सल के लिए सामान्य से अधिक ठंड"},
    "warn_humid": {"en": "High humidity raises disease and pest risk", "hi": "अधिक आर्द्रता से रोग और कीट का खतरा बढ़ता है"},
    "warn_loss": {"en": "Expected to make a loss at these prices and costs", "hi": "इन भाव और लागत पर घाटे की संभावना"},
    "warn_bad_year_loss": {"en": "Could make a loss in a bad year", "hi": "खराब साल में घाटा हो सकता है"},
    "warn_high_capital": {"en": "Needs high investment or has thin margins, so keep a cash buffer", "hi": "अधिक निवेश या कम मार्जिन, नकद बचत रखें"},

    # ---------- yield calculator ----------
    "yld_title": {"en": "Yield & profit calculator", "hi": "उपज और मुनाफ़ा कैलकुलेटर"},
    "yld_sub": {"en": "Pick one crop to see its expected harvest, money and how weather changes the outcome.",
                "hi": "एक फ़सल चुनें और देखें संभावित पैदावार, पैसा, और मौसम का असर।"},
    "est_yield": {"en": "Expected yield", "hi": "संभावित उपज"},
    "vs_avg": {"en": "{pct:+.1f}% vs district average", "hi": "ज़िला औसत से {pct:+.1f}%"},
    "total_harvest": {"en": "Total harvest", "hi": "कुल पैदावार"},
    "gross_revenue": {"en": "Gross revenue", "hi": "कुल आमदनी"},
    "net_profit": {"en": "Net profit", "hi": "शुद्ध मुनाफ़ा"},
    "range_80": {"en": "80% likely range", "hi": "80% संभावित दायरा"},
    "whatif": {"en": "What if the weather changes?", "hi": "अगर मौसम बदले तो?"},
    "whatif_var": {"en": "Change", "hi": "बदलें"},
    "whatif_note": {"en": "Line = predicted yield, band = likely range, dot = your current input. Other inputs are held fixed.",
                    "hi": "रेखा = अनुमानित उपज, पट्टी = संभावित दायरा, बिंदु = आपका वर्तमान इनपुट। बाकी इनपुट स्थिर रखे गए हैं।"},
    "history": {"en": "Past yields in {district}", "hi": "{district} में पिछली उपज"},
    "your_forecast": {"en": "Your forecast", "hi": "आपका अनुमान"},
    "season_auto": {"en": "Season: {season}", "hi": "मौसम: {season}"},

    # ---------- insights ----------
    "ins_title": {"en": "Data insights", "hi": "डेटा विश्लेषण"},
    "ins_sub": {"en": "Explore the cleaned historical data behind the predictions.",
                "hi": "अनुमानों के पीछे के साफ़ किए गए पुराने आँकड़े देखें।"},
    "map_title": {"en": "District map", "hi": "ज़िला नक्शा"},
    "map_metric": {"en": "Show", "hi": "दिखाएँ"},
    "m_yield": {"en": "Average yield", "hi": "औसत उपज"},
    "m_price": {"en": "Average price", "hi": "औसत भाव"},
    "m_revenue": {"en": "Average revenue / ha", "hi": "औसत आमदनी / हे."},
    "trend_yield": {"en": "Yield over the years", "hi": "वर्षों में उपज"},
    "trend_price": {"en": "Market price over the years", "hi": "वर्षों में मंडी भाव"},
    "weather_by_district": {"en": "Typical season weather by district", "hi": "ज़िलेवार सामान्य मौसम"},
    "rank_districts": {"en": "District ranking", "hi": "ज़िलों की रैंकिंग"},
    "all_districts": {"en": "All districts", "hi": "सभी ज़िले"},
    "download_data": {"en": "Download cleaned data (CSV)", "hi": "साफ़ डेटा डाउनलोड करें (CSV)"},

    # ---------- models ----------
    "mdl_title": {"en": "Model performance", "hi": "मॉडल प्रदर्शन"},
    "mdl_sub": {"en": "How accurate are the yield forecasts, and which model is used?",
                "hi": "उपज के अनुमान कितने सटीक हैं, और कौन-सा मॉडल इस्तेमाल होता है?"},
    "best_model": {"en": "Selected model", "hi": "चुना गया मॉडल"},
    "cv_title": {"en": "Cross-validation (5-fold × 3 repeats)", "hi": "क्रॉस-वैलिडेशन (5-फ़ोल्ड × 3 बार)"},
    "holdout_title": {"en": "Future test: train on 2019–2023, predict 2024", "hi": "भविष्य परीक्षण: 2019–2023 पर सीखा, 2024 का अनुमान"},
    "mape_chart": {"en": "Average % error (lower is better)", "hi": "औसत % त्रुटि (कम बेहतर)"},
    "pva": {"en": "Predicted vs actual (out-of-fold)", "hi": "अनुमानित बनाम वास्तविक (आउट-ऑफ़-फ़ोल्ड)"},
    "actual": {"en": "Actual yield (t/ha)", "hi": "वास्तविक उपज (टन/हे.)"},
    "predicted": {"en": "Predicted yield (t/ha)", "hi": "अनुमानित उपज (टन/हे.)"},
    "importance": {"en": "What drives the forecast?", "hi": "अनुमान किन बातों पर निर्भर है?"},
    "importance_note": {"en": "Permutation importance on the 2024 test year: how much error rises when a feature is shuffled.",
                        "hi": "2024 परीक्षण वर्ष पर परम्यूटेशन महत्व: किसी फ़ीचर को मिलाने पर त्रुटि कितनी बढ़ती है।"},
    "log_scale": {"en": "Log scale", "hi": "लॉग स्केल"},
    "vs_baseline": {"en": "{d:+.2f} pts vs baseline", "hi": "आधार रेखा से {d:+.2f} अंक"},
    "within_crop_r2": {"en": "2024 R² within crop", "hi": "2024 फ़सल-भीतर R²"},
    "cv_mape": {"en": "Cross-validation error", "hi": "क्रॉस-वैलिडेशन त्रुटि"},
    "holdout_mape": {"en": "2024 test error", "hi": "2024 परीक्षण त्रुटि"},
    "offline_map": {"en": "Simple map (no internet needed)", "hi": "सादा नक्शा (इंटरनेट ज़रूरी नहीं)"},
    "error_by_crop": {"en": "Error by crop", "hi": "फ़सलवार त्रुटि"},
    "metric_help": {
        "en": "MAE / RMSE: average error in t/ha. MAPE: average % error (fair across crops). R²: share of variation explained. Within-crop R²: variation explained *inside* each crop (the honest test, since plain R² is inflated by potato vs mustard). The baseline simply predicts each crop's average.",
        "hi": "MAE / RMSE: टन/हे. में औसत त्रुटि। MAPE: औसत % त्रुटि (सभी फ़सलों के लिए बराबर)। R²: समझाया गया उतार-चढ़ाव। फ़सल-भीतर R²: हर फ़सल के *अंदर* का उतार-चढ़ाव (असली परीक्षण, क्योंकि साधारण R² आलू बनाम सरसों के अंतर से बढ़ जाता है)। आधार रेखा हर फ़सल का औसत बताती है।"},
    "honest_note": {
        "en": "Honest reading: the selected model beats the crop-average baseline on both tests, and rainfall is the main weather signal. Within a crop, most year-to-year variation is still unexplained, so treat ranges, not single numbers, as the forecast.",
        "hi": "सच्चा निष्कर्ष: चुना गया मॉडल दोनों परीक्षणों में फ़सल-औसत आधार रेखा से बेहतर है, और वर्षा मौसम का मुख्य संकेत है। फिर भी एक फ़सल के भीतर साल-दर-साल का ज़्यादातर बदलाव अभी समझाया नहीं जा सका, इसलिए एक संख्या की जगह दायरे को अनुमान मानें।"},
    "retrain": {"en": "Retrain models now", "hi": "मॉडल फिर से प्रशिक्षित करें"},
    "retrained": {"en": "Models retrained.", "hi": "मॉडल फिर से प्रशिक्षित हो गए।"},
    "trained_at": {"en": "Trained {when} · scikit-learn {ver} · {secs}s", "hi": "प्रशिक्षित {when} · scikit-learn {ver} · {secs} से."},

    # ---------- about ----------
    "about_title": {"en": "About AgriPredict", "hi": "एग्रीप्रेडिक्ट के बारे में"},
    "about_body": {
        "en": "AgriPredict is a crop recommendation and yield prediction system for ten districts of Uttar Pradesh. It joins three datasets (crop production, seasonal weather and mandi prices, 2019–2024), trains and compares machine-learning models, and turns yield forecasts into a farmer-friendly, explained recommendation.",
        "hi": "एग्रीप्रेडिक्ट उत्तर प्रदेश के दस ज़िलों के लिए फ़सल सुझाव और उपज अनुमान प्रणाली है। यह तीन डेटासेट (फ़सल उत्पादन, मौसमी मौसम और मंडी भाव, 2019–2024) को जोड़ता है, मशीन लर्निंग मॉडलों को प्रशिक्षित कर उनकी तुलना करता है, और उपज के अनुमान को किसान के लिए आसान, समझाए गए सुझाव में बदलता है।"},
    "pipeline_title": {"en": "Pipeline", "hi": "प्रक्रिया"},
    "pipeline_steps": {
        "en": "Load & clean three CSVs|Join on district, year, season (and crop)|Train 5 models on log-yield|Validate: repeated CV + 2024 test|Forecast yield with 80% range|Convert to profit, climate fit and risk|Rank by your priority & explain",
        "hi": "तीन CSV लोड और साफ़ करें|ज़िला, वर्ष, मौसम (और फ़सल) पर जोड़ें|लॉग-उपज पर 5 मॉडल प्रशिक्षित करें|जाँच: बार-बार CV + 2024 परीक्षण|80% दायरे के साथ उपज अनुमान|मुनाफ़ा, जलवायु अनुकूलता और जोखिम निकालें|आपकी प्राथमिकता से क्रम और कारण"},
    "cleaning_title": {"en": "Data cleaning log", "hi": "डेटा सफ़ाई रिकॉर्ड"},
    "cl_dupes": {"en": "Duplicate rows removed", "hi": "दोहराई गई पंक्तियाँ हटाईं"},
    "cl_missing": {"en": "Corrupted rows with no valid yield dropped", "hi": "बिना सही उपज वाली खराब पंक्तियाँ हटाईं"},
    "cl_outliers": {"en": "Extreme outliers dropped", "hi": "अत्यधिक असामान्य मान हटाए"},
    "cl_weather": {"en": "Weather gaps filled (same district & season median)", "hi": "मौसम की कमी भरी (उसी ज़िले व मौसम का माध्यिका)"},
    "cl_price": {"en": "Price gaps filled (same district & crop median)", "hi": "भाव की कमी भरी (उसी ज़िले व फ़सल का माध्यिका)"},
    "cl_final": {"en": "Final modelling records", "hi": "अंतिम मॉडलिंग रिकॉर्ड"},
    "scoring_title": {"en": "How the recommendation score works", "hi": "सुझाव स्कोर कैसे बनता है"},
    "scoring_body": {
        "en": "Profit = yield × 10 quintals/tonne × expected price − cultivation cost.  \nClimate fit = closeness of your weather to the conditions of the crop's best past harvests (0–100).  \nRisk = yield & price volatility, profit margin and money at stake (0–100).  \nScore = weighted mix of profit, climate fit and safety. Weights depend on your priority (Balanced 45/35/20, Max profit 70/20/10, Low risk 25/30/45, Climate fit 20/60/20).",
        "hi": "मुनाफ़ा = उपज × 10 क्विंटल/टन × संभावित भाव − खेती की लागत।  \nजलवायु अनुकूलता = आपके मौसम का फ़सल की सबसे अच्छी पिछली पैदावार वाले मौसम से मेल (0–100)।  \nजोखिम = उपज व भाव का उतार-चढ़ाव, मुनाफ़े का मार्जिन और लगा पैसा (0–100)।  \nस्कोर = मुनाफ़ा, जलवायु अनुकूलता और सुरक्षा का भारित मिश्रण। भार आपकी प्राथमिकता पर निर्भर (संतुलित 45/35/20, अधिकतम मुनाफ़ा 70/20/10, कम जोखिम 25/30/45, जलवायु 20/60/20)।"},
    "limits_title": {"en": "Limitations", "hi": "सीमाएँ"},
    "limits_body": {
        "en": "Prototype data for 10 districts and 6 crops (2019–2024), not official statistics.|Soil type, irrigation, seed variety, pests and MSP are not in the data.|Cultivation costs are illustrative defaults, so enter your own.|Six years is short: forecasts beyond 2025–26 grow less reliable.",
        "hi": "10 ज़िलों और 6 फ़सलों (2019–2024) का प्रोटोटाइप डेटा, सरकारी आँकड़े नहीं।|मिट्टी का प्रकार, सिंचाई, बीज की किस्म, कीट और MSP डेटा में नहीं हैं।|खेती की लागत केवल उदाहरण है, अपनी लागत डालें।|छह साल का डेटा कम है: 2025–26 के बाद के अनुमान कम भरोसेमंद।"},
    "tech_title": {"en": "Built with", "hi": "तकनीक"},
}


def t(key: str, lang: str = "en", **params) -> str:
    entry = TEXT.get(key)
    if entry is None:
        return key
    text = entry.get(lang) or entry.get("en", key)
    return text.format(**params) if params else text


def crop_name(crop: str, lang: str) -> str:
    return CROPS.get(crop, {}).get(lang, crop)


def crop_short(crop: str, lang: str) -> str:
    """Crop name without the bracketed alternative, for charts and tight spaces."""
    return crop_name(crop, lang).split(" (")[0]


def district_name(d: str, lang: str) -> str:
    return DISTRICTS.get(d, d) if lang == "hi" else d


def season_name(s: str, lang: str, short: bool = False) -> str:
    table = SEASONS_SHORT if short else SEASONS
    return table.get(s, {}).get(lang, s)


def model_name(m: str, lang: str) -> str:
    return MODELS.get(m, {}).get(lang, m)


def feature_name(f: str, lang: str) -> str:
    return FEATURES.get(f, {}).get(lang, f)
