"""Crop recommendation engine.

The first version ranked all six crops by raw tonnes/hectare, so potato (~21 t/ha)
always won, even in Kharif, when it is not grown. This engine instead:

1. considers only crops grown in the chosen season;
2. converts predicted yield into money: revenue = yield x 10 quintals/t x expected price,
   profit = revenue - cultivation cost (both editable by the user);
3. scores climate suitability by how close the entered weather is to the conditions
   under which that crop has done well historically;
4. scores risk from yield and price volatility, profit margin and money invested;
5. combines profit, suitability and safety with weights chosen by the user's priority;
6. returns plain-language reasons and warnings (translated in the UI).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from . import config as C
from .data import projected_price
from .modeling import make_input, predict_yield, training_area

Z_FOR_P10 = 1.2816  # 10th percentile of a normal distribution


@dataclass
class RecInput:
    district: str
    season: str
    year: int
    rainfall: float
    temperature: float
    humidity: float
    farm_area_ha: float
    priority: str = "balanced"
    model_name: str | None = None
    price_override: dict = field(default_factory=dict)   # crop -> ₹/quintal
    cost_override: dict = field(default_factory=dict)    # crop -> ₹/ha


def suitability(lookups: dict, crop: str, weather: dict) -> tuple[float, dict]:
    """0-100 score; 100 = matches the weather of the crop's best historical yields."""
    prof = lookups["crop_profiles"][crop]
    z = {}
    for col, val in weather.items():
        p = prof[col]
        z[col] = (val - p["best"]) / max(p["std"], 1e-6)
    score = 100 * float(np.exp(-0.5 * np.mean([v ** 2 for v in z.values()]) / 2.0))
    return score, z


def risk_score(cv_yield: float, cv_price: float, margin: float, cost_share: float) -> float:
    """0-100, higher = riskier. Blends revenue volatility, thin margins and capital at stake."""
    revenue_cv = float(np.sqrt(cv_yield ** 2 + cv_price ** 2))
    vol = min(revenue_cv / 0.20, 1.0)
    thin = 1.0 - float(np.clip(margin, 0.0, 1.0))
    return float(100 * np.clip(0.4 * vol + 0.4 * thin + 0.2 * cost_share, 0, 1))


def risk_level(score: float) -> str:
    return "low" if score < 40 else "medium" if score < 60 else "high"


def recommend(bundle: dict, inp: RecInput) -> pd.DataFrame:
    lk = bundle["lookups"]
    model_name = inp.model_name or bundle["best_model"]
    crops = lk["season_crops"].get(inp.season, [])
    if not crops:
        return pd.DataFrame()

    weather = {"Rainfall_mm": inp.rainfall, "Avg_Temperature_C": inp.temperature,
               "Humidity_percent": inp.humidity}
    ref_area = training_area(bundle)
    frame = pd.concat([make_input(inp.district, c, inp.rainfall, inp.temperature, inp.humidity,
                                  ref_area, inp.year) for c in crops], ignore_index=True)
    preds = predict_yield(bundle, model_name, frame)

    max_cost = max(C.DEFAULT_COST_PER_HA.values())
    rows = []
    for i, crop in enumerate(crops):
        y, lo, hi = preds.loc[i, ["pred", "low", "high"]]
        price = inp.price_override.get(crop) or projected_price(lk, inp.district, crop, inp.year)
        cost = inp.cost_override.get(crop) or C.DEFAULT_COST_PER_HA.get(crop, 40000)
        revenue = y * C.QUINTALS_PER_TONNE * price
        profit = revenue - cost

        stats = lk["yield_stats"].get(f"{inp.district}|{crop}", {})
        fallback = lk["crop_cv"][crop]
        cv_y = stats.get("cv") if stats.get("cv") == stats.get("cv") else fallback["cv"]
        cv_p = stats.get("price_cv") if stats.get("price_cv") == stats.get("price_cv") else fallback["price_cv"]
        hist_mean = stats.get("mean", lk["crop_yield_mean"][crop])

        revenue_cv = float(np.sqrt(cv_y ** 2 + cv_p ** 2))
        bad_year_profit = revenue * (1 - Z_FOR_P10 * revenue_cv) - cost
        margin = profit / revenue if revenue > 0 else -1
        risk = risk_score(cv_y, cv_p, margin, min(cost / max_cost, 1.0))
        suit, z = suitability(lk, crop, weather)

        rows.append({
            "Crop": crop,
            "Yield_t_ha": y, "Yield_low": lo, "Yield_high": hi,
            "Yield_vs_avg_pct": 100 * (y / hist_mean - 1),
            "Price_q": price, "Cost_ha": cost,
            "Revenue_ha": revenue, "Profit_ha": profit,
            "Bad_year_profit_ha": bad_year_profit,
            "Profit_total": profit * inp.farm_area_ha,
            "Production_q_total": y * C.QUINTALS_PER_TONNE * inp.farm_area_ha,
            "ROI_pct": 100 * profit / cost if cost else np.nan,
            "Suitability": suit, "Risk": risk, "Risk_level": risk_level(risk),
            "z": z,
        })

    out = pd.DataFrame(rows)
    w_profit, w_suit, w_safe = C.PRIORITY_WEIGHTS.get(inp.priority, C.PRIORITY_WEIGHTS["balanced"])
    top_profit = out["Profit_ha"].max()
    profit_norm = (out["Profit_ha"].clip(lower=0) / top_profit) if top_profit > 0 else 0.0
    out["Score"] = 100 * (w_profit * profit_norm + w_suit * out["Suitability"] / 100
                          + w_safe * (1 - out["Risk"] / 100))
    out = out.sort_values("Score", ascending=False).reset_index(drop=True)
    out.insert(0, "Rank", np.arange(1, len(out) + 1))
    out["Reasons"] = [_reasons(out, i) for i in range(len(out))]
    out["Warnings"] = [_warnings(r) for _, r in out.iterrows()]
    return out


def _reasons(out: pd.DataFrame, i: int) -> list[tuple[str, dict]]:
    """Translation keys + parameters explaining why a crop ranks where it does."""
    r = out.iloc[i]
    reasons = []
    if r["Profit_ha"] == out["Profit_ha"].max():
        reasons.append(("reason_top_profit", {}))
    if r["Suitability"] == out["Suitability"].max():
        reasons.append(("reason_best_climate", {}))
    elif r["Suitability"] >= 70:
        reasons.append(("reason_good_climate", {}))
    if r["Risk_level"] == "low":
        reasons.append(("reason_low_risk", {}))
    if r["Yield_vs_avg_pct"] >= 3:
        reasons.append(("reason_above_avg_yield", {"pct": r["Yield_vs_avg_pct"]}))
    if r["ROI_pct"] >= 100:
        reasons.append(("reason_high_roi", {"pct": r["ROI_pct"]}))
    if r["Bad_year_profit_ha"] > 0:
        reasons.append(("reason_safe_bad_year", {}))
    if not reasons:
        reasons.append(("reason_fallback", {}))
    return reasons


def _warnings(r: pd.Series) -> list[tuple[str, dict]]:
    warn = []
    z = r["z"]
    if z["Rainfall_mm"] < -1.5:
        warn.append(("warn_low_rain", {}))
    elif z["Rainfall_mm"] > 1.5:
        warn.append(("warn_high_rain", {}))
    if z["Avg_Temperature_C"] > 1.5:
        warn.append(("warn_hot", {}))
    elif z["Avg_Temperature_C"] < -1.5:
        warn.append(("warn_cold", {}))
    if z["Humidity_percent"] > 1.5:
        warn.append(("warn_humid", {}))
    if r["Profit_ha"] < 0:
        warn.append(("warn_loss", {}))
    elif r["Bad_year_profit_ha"] < 0:
        warn.append(("warn_bad_year_loss", {}))
    if r["Risk_level"] == "high":
        warn.append(("warn_high_capital", {}))
    return warn


def sensitivity(bundle: dict, model_name: str, district: str, crop: str, year: int,
                base_weather: dict, variable: str, lo: float, hi: float, n: int = 40) -> pd.DataFrame:
    """Predicted yield as one weather variable sweeps from lo to hi (others fixed)."""
    grid = np.linspace(lo, hi, n)
    ref_area = training_area(bundle)
    frames = []
    for v in grid:
        w = dict(base_weather)
        w[variable] = v
        frames.append(make_input(district, crop, w["Rainfall_mm"], w["Avg_Temperature_C"],
                                 w["Humidity_percent"], ref_area, year))
    frame = pd.concat(frames, ignore_index=True)
    p = predict_yield(bundle, model_name, frame)
    return pd.DataFrame({"x": grid, "pred": p["pred"], "low": p["low"], "high": p["high"]})
