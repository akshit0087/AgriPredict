"""Project-wide constants: paths, crop metadata, district coordinates and defaults."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
MODEL_DIR = ROOT / "models"
BUNDLE_PATH = MODEL_DIR / "agripredict_bundle.joblib"
METRICS_PATH = MODEL_DIR / "model_metrics.json"
PROCESSED_PATH = MODEL_DIR / "processed_dataset.csv"

RAW_FILES = {
    "crop": DATA_DIR / "crop_production.csv",
    "weather": DATA_DIR / "weather_data.csv",
    "market": DATA_DIR / "market_prices.csv",
}

WEATHER_COLS = ["Rainfall_mm", "Avg_Temperature_C", "Humidity_percent"]
NUMERIC_FEATURES = WEATHER_COLS + ["Area_hectare", "Year"]
CATEGORICAL_FEATURES = ["Crop", "District"]
FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES
TARGET = "Yield_tonne_per_hectare"

RANDOM_STATE = 42
HOLDOUT_YEAR = 2024          # temporal hold-out: train on earlier years, test on this one
QUINTALS_PER_TONNE = 10
ACRE_TO_HECTARE = 0.404686

CROP_EMOJI = {
    "Rice": "🍚", "Maize": "🌽", "Arhar": "🫘",
    "Wheat": "🌾", "Potato": "🥔", "Mustard": "🌼",
}

CROP_COLORS = {  # distinct within each season
    "Rice": "#2E8B57", "Maize": "#E07B00", "Arhar": "#8E3B46",
    "Wheat": "#C99A06", "Potato": "#6B4F3A", "Mustard": "#7FA31A",
}

# Illustrative cost of cultivation (₹ per hectare). These are rough planning
# defaults only; the app lets users edit them for their own farm.
DEFAULT_COST_PER_HA = {
    "Rice": 55000, "Maize": 40000, "Arhar": 32000,
    "Wheat": 45000, "Potato": 125000, "Mustard": 30000,
}

# Approximate district headquarters coordinates (lat, lon) for the map.
DISTRICT_COORDS = {
    "Agra": (27.18, 78.01), "Bareilly": (28.37, 79.43), "Gorakhpur": (26.76, 83.37),
    "Jhansi": (25.45, 78.57), "Kanpur Nagar": (26.45, 80.33), "Lucknow": (26.85, 80.95),
    "Meerut": (28.98, 77.71), "Moradabad": (28.84, 78.77), "Prayagraj": (25.44, 81.85),
    "Varanasi": (25.32, 82.97),
}

PRIORITY_WEIGHTS = {
    # (profit, climate suitability, safety)
    "balanced": (0.45, 0.35, 0.20),
    "profit": (0.70, 0.20, 0.10),
    "low_risk": (0.25, 0.30, 0.45),
    "climate": (0.20, 0.60, 0.20),
}
