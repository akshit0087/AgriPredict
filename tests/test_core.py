"""Core tests: data cleaning, models, recommender, formatting and translations."""
import numpy as np
import pytest

from agripredict import config as C
from agripredict.data import build_dataset
from agripredict.i18n import CROPS, DISTRICTS, TEXT
from agripredict.modeling import load_or_train, make_input, predict_yield, training_area
from agripredict.recommend import RecInput, recommend
from agripredict.ui import indian_group, money


@pytest.fixture(scope="session")
def bundle():
    return load_or_train()


def test_cleaning_drops_corrupted_rows_and_fills_gaps():
    df, report = build_dataset()
    assert report["missing_yield_dropped"] == 7
    assert sum(report["duplicates_removed"].values()) == 3
    assert df[C.FEATURES + [C.TARGET, "Price_per_Quintal"]].isna().sum().sum() == 0
    # Every crop keeps a realistic yield range (no 0.2 t/ha corrupted labels).
    assert (df.groupby("Crop")[C.TARGET].min() > 0.8).all()


def test_season_aware_weather_imputation():
    df, _ = build_dataset()
    rabi = df[df["Season"] == "Rabi"]["Avg_Temperature_C"]
    assert rabi.max() < 26  # a Kharif-level value never leaks into Rabi


def test_best_model_beats_baseline(bundle):
    cv = {r["Model"]: r for r in bundle["cv_metrics"]}
    ho = {r["Model"]: r for r in bundle["holdout_metrics"]}
    best = bundle["best_model"]
    assert cv[best]["MAPE"] < cv["Crop-average baseline"]["MAPE"]
    assert ho[best]["MAPE"] < ho["Crop-average baseline"]["MAPE"]


def test_prediction_range_is_ordered(bundle):
    frame = make_input("Lucknow", "Wheat", 250, 20, 60, training_area(bundle), 2026)
    p = predict_yield(bundle, bundle["best_model"], frame).iloc[0]
    assert 0 < p["low"] < p["pred"] < p["high"]
    assert 2.5 < p["pred"] < 5.5


@pytest.mark.parametrize("season", ["Kharif", "Rabi"])
def test_recommend_only_season_crops(bundle, season):
    w = bundle["lookups"]["weather_normals"][f"Lucknow|{season}"]
    res = recommend(bundle, RecInput("Lucknow", season, 2026, w["Rainfall_mm"], w["Avg_Temperature_C"],
                                     w["Humidity_percent"], 1.0))
    assert set(res["Crop"]) == set(bundle["lookups"]["season_crops"][season])
    assert list(res["Rank"]) == list(range(1, len(res) + 1))
    assert res["Score"].is_monotonic_decreasing
    if season == "Kharif":
        assert "Potato" not in set(res["Crop"])


def test_priority_and_overrides_change_result(bundle):
    w = bundle["lookups"]["weather_normals"]["Agra|Rabi"]
    base = dict(district="Agra", season="Rabi", year=2026, rainfall=w["Rainfall_mm"],
                temperature=w["Avg_Temperature_C"], humidity=w["Humidity_percent"], farm_area_ha=1.0)
    a = recommend(bundle, RecInput(**base))
    b = recommend(bundle, RecInput(**base, price_override={"Wheat": 9000}))
    assert b.set_index("Crop").loc["Wheat", "Profit_ha"] > a.set_index("Crop").loc["Wheat", "Profit_ha"]
    c = recommend(bundle, RecInput(**base, cost_override={"Potato": 900000}))
    assert c.set_index("Crop").loc["Potato", "Profit_ha"] < 0
    assert ("warn_loss", {}) in c.set_index("Crop").loc["Potato", "Warnings"]


def test_farm_area_scales_profit_linearly(bundle):
    w = bundle["lookups"]["weather_normals"]["Meerut|Kharif"]
    args = ("Meerut", "Kharif", 2026, w["Rainfall_mm"], w["Avg_Temperature_C"], w["Humidity_percent"])
    one = recommend(bundle, RecInput(*args, 1.0)).set_index("Crop")
    ten = recommend(bundle, RecInput(*args, 10.0)).set_index("Crop")
    assert np.allclose(ten["Profit_total"], one["Profit_total"] * 10)


def test_indian_number_format():
    assert indian_group(1234567) == "12,34,567"
    assert indian_group(999) == "999"
    assert money(250000, "en") == "₹2.50 lakh"
    assert money(250000, "hi") == "₹2.50 लाख"
    assert money(-45000, "en") == "-₹45,000"


def test_every_text_has_english_and_hindi():
    missing = [k for k, v in TEXT.items() if not v.get("en") or not v.get("hi")]
    assert not missing, missing
    df, _ = build_dataset()
    assert set(df["Crop"]) <= set(CROPS)
    assert set(df["District"]) <= set(DISTRICTS)
    assert set(df["District"]) <= set(C.DISTRICT_COORDS)
