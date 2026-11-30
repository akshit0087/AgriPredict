"""Data loading, cleaning and integration.

Cleaning rules (each one is logged in the cleaning report shown in the app):
1. Exact duplicate rows are removed from every raw file.
2. Crop rows with a missing yield are dropped. In the supplied data these rows
   are corrupted (production / area works out to 0.2 t/ha for every crop), so
   recomputing or median-filling them would plant wrong labels.
3. Rows whose yield is an extreme outlier for that crop (robust z-score > 5) are dropped.
4. Missing weather values are filled with the median for the same district *and season*
   (a Rabi gap is never filled with a Kharif value).
5. Missing prices are filled with the median for the same district and crop.
"""
from __future__ import annotations

import hashlib

import numpy as np
import pandas as pd

from .config import RAW_FILES, TARGET, WEATHER_COLS

KEYS = ["State", "District", "Year", "Season"]


def data_fingerprint() -> str:
    """Hash of the raw CSVs so cached models retrain automatically when data changes."""
    h = hashlib.sha256()
    for path in RAW_FILES.values():
        h.update(path.read_bytes())
    return h.hexdigest()[:16]


def _strip_text(frame: pd.DataFrame) -> pd.DataFrame:
    for col in frame.columns:
        if frame[col].dtype == object or str(frame[col].dtype).startswith("str"):
            frame[col] = frame[col].astype(str).str.strip()
    return frame


def load_raw() -> dict[str, pd.DataFrame]:
    return {name: _strip_text(pd.read_csv(path)) for name, path in RAW_FILES.items()}


def build_dataset() -> tuple[pd.DataFrame, dict]:
    """Return the cleaned, merged modelling table and a cleaning report."""
    raw = load_raw()
    report: dict = {"raw_rows": {k: int(len(v)) for k, v in raw.items()}}

    crop, weather, market = (raw[k].copy() for k in ("crop", "weather", "market"))

    report["duplicates_removed"] = {}
    for name, frame in (("crop", crop), ("weather", weather), ("market", market)):
        before = len(frame)
        frame.drop_duplicates(inplace=True)
        report["duplicates_removed"][name] = int(before - len(frame))

    # Rule 2: drop rows with no usable yield label.
    missing_yield = crop[TARGET].isna() | crop["Area_hectare"].isna()
    report["missing_yield_dropped"] = int(missing_yield.sum())
    crop = crop.loc[~missing_yield].copy()

    # Rule 3: robust outlier screen on log-yield within each crop.
    log_y = np.log(crop[TARGET].clip(lower=1e-6))
    med = log_y.groupby(crop["Crop"]).transform("median")
    mad = (log_y - med).abs().groupby(crop["Crop"]).transform("median").replace(0, np.nan)
    robust_z = 0.6745 * (log_y - med) / mad
    outliers = robust_z.abs() > 5
    report["outliers_dropped"] = int(outliers.sum())
    crop = crop.loc[~outliers].copy()

    # Rule 4: season-aware weather imputation.
    report["weather_imputed"] = int(weather[WEATHER_COLS].isna().sum().sum())
    for col in WEATHER_COLS:
        weather[col] = weather[col].fillna(
            weather.groupby(["District", "Season"])[col].transform("median")
        )
        weather[col] = weather[col].fillna(weather.groupby("Season")[col].transform("median"))

    # Rule 5: crop-aware price imputation.
    report["price_imputed"] = int(market["Price_per_Quintal"].isna().sum())
    market["Price_per_Quintal"] = market["Price_per_Quintal"].fillna(
        market.groupby(["District", "Crop"])["Price_per_Quintal"].transform("median")
    )
    market["Price_per_Quintal"] = market["Price_per_Quintal"].fillna(
        market.groupby("Crop")["Price_per_Quintal"].transform("median")
    )

    df = crop.merge(weather, on=KEYS, how="left").merge(market, on=KEYS + ["Crop"], how="left")
    df["Price_per_Quintal"] = df["Price_per_Quintal"].fillna(
        df.groupby("Crop")["Price_per_Quintal"].transform("median")
    )
    df = df.dropna(subset=WEATHER_COLS + [TARGET]).reset_index(drop=True)
    df["Year"] = df["Year"].astype(int)
    df["Revenue_per_ha"] = df[TARGET] * 10 * df["Price_per_Quintal"]

    report["final_rows"] = int(len(df))
    report["districts"] = int(df["District"].nunique())
    report["crops"] = int(df["Crop"].nunique())
    report["years"] = [int(df["Year"].min()), int(df["Year"].max())]
    return df, report


def _detrended_cv(group: pd.DataFrame, col: str) -> float:
    """Coefficient of variation after removing a linear year trend."""
    if len(group) < 3:
        return np.nan
    x = group["Year"].to_numpy(float)
    y = group[col].to_numpy(float)
    coef = np.polyfit(x, y, 1)
    resid = y - np.polyval(coef, x)
    return float(resid.std(ddof=1) / y.mean())


def _project_price(group: pd.DataFrame) -> pd.Series:
    """Linear price trend per district+crop -> slope, intercept and last observed price."""
    x = group["Year"].to_numpy(float)
    y = group["Price_per_Quintal"].to_numpy(float)
    slope, intercept = np.polyfit(x, y, 1) if len(group) >= 3 else (0.0, float(y.mean()))
    last_year = int(x.max())
    return pd.Series({"slope": slope, "intercept": intercept,
                      "last_price": float(y[x.argmax()]), "last_year": last_year})


def build_lookups(df: pd.DataFrame) -> dict:
    """Pre-computed tables used by the recommender and the UI."""
    crop_season = df.groupby("Crop")["Season"].agg(lambda s: s.mode().iat[0]).to_dict()
    seasons = sorted(df["Season"].unique().tolist())
    season_crops = {s: sorted(c for c, ss in crop_season.items() if ss == s) for s in seasons}

    # Typical weather per district & season (mean, min, max).
    weather = df.drop_duplicates(subset=["District", "Year", "Season"])
    normals = weather.groupby(["District", "Season"])[WEATHER_COLS].mean()
    weather_normals = {f"{d}|{s}": row.to_dict() for (d, s), row in normals.iterrows()}
    w_range = weather.groupby("Season")[WEATHER_COLS].agg(["min", "max"])
    weather_ranges = {
        s: {c: (float(w_range.loc[s, (c, "min")]), float(w_range.loc[s, (c, "max")])) for c in WEATHER_COLS}
        for s in seasons
    }

    # Climate profile per crop: conditions under which it was grown, and the
    # yield-weighted "sweet spot" (weather of the best-yielding quarter of records).
    profiles = {}
    for crop, g in df.groupby("Crop"):
        top = g[g["Yield_tonne_per_hectare"] >= g["Yield_tonne_per_hectare"].quantile(0.75)]
        profiles[crop] = {
            c: {"mean": float(g[c].mean()), "std": float(g[c].std(ddof=1)) or 1.0,
                "best": float(top[c].mean())}
            for c in WEATHER_COLS
        }

    yield_stats = {}
    for (district, crop), g in df.groupby(["District", "Crop"]):
        yield_stats[f"{district}|{crop}"] = {
            "mean": float(g["Yield_tonne_per_hectare"].mean()),
            "cv": _detrended_cv(g, "Yield_tonne_per_hectare"),
            "price_cv": _detrended_cv(g, "Price_per_Quintal"),
        }
    crop_yield_mean = df.groupby("Crop")["Yield_tonne_per_hectare"].mean().to_dict()
    crop_cv = {
        crop: {
            "cv": float(np.nanmedian([v["cv"] for k, v in yield_stats.items() if k.endswith(f"|{crop}")])),
            "price_cv": float(np.nanmedian([v["price_cv"] for k, v in yield_stats.items() if k.endswith(f"|{crop}")])),
        }
        for crop in crop_season
    }

    trends = df.groupby(["District", "Crop"])[["Year", "Price_per_Quintal"]].apply(_project_price)
    price_trend = {f"{d}|{c}": row.to_dict() for (d, c), row in trends.iterrows()}

    return {
        "districts": sorted(df["District"].unique().tolist()),
        "crops": sorted(crop_season),
        "seasons": seasons,
        "crop_season": crop_season,
        "season_crops": season_crops,
        "weather_normals": weather_normals,
        "weather_ranges": weather_ranges,
        "crop_profiles": profiles,
        "yield_stats": yield_stats,
        "crop_yield_mean": crop_yield_mean,
        "crop_cv": crop_cv,
        "price_trend": price_trend,
        "year_min": int(df["Year"].min()),
        "year_max": int(df["Year"].max()),
    }


def projected_price(lookups: dict, district: str, crop: str, year: int) -> float:
    """Trend-projected price (₹/quintal), kept within ±25% of the last observed price."""
    t = lookups["price_trend"].get(f"{district}|{crop}")
    if t is None:
        return float("nan")
    raw = t["slope"] * year + t["intercept"]
    return float(np.clip(raw, 0.8 * t["last_price"], 1.25 * t["last_price"]))
