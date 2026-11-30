"""Model training, evaluation and prediction.

Improvements over the first version:
* Every model is a scikit-learn Pipeline (one-hot encoding lives inside the model,
  unknown categories are handled, no manual column re-indexing).
* Yield is modelled on a log scale, so a 10% error on potato (≈21 t/ha) and a 10%
  error on mustard (≈1.3 t/ha) count the same.
* Market price is no longer a yield feature: price does not cause yield and is not
  known at sowing time.
* Models are compared against a crop-average baseline using repeated 5-fold
  cross-validation *and* a temporal hold-out (train ≤2023, test on 2024).
* Each prediction comes with an 80% range from out-of-fold (conformal) residuals.
"""
from __future__ import annotations

import json
import time
import warnings
from datetime import datetime

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.base import BaseEstimator, RegressorMixin, clone
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import RepeatedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeRegressor

from . import config as C
from .data import build_dataset, build_lookups, data_fingerprint


class CropAverageBaseline(BaseEstimator, RegressorMixin):
    """Predicts the historical average yield of the crop. Any useful model must beat this."""

    def fit(self, X, y):
        y = np.asarray(y, float)
        self.means_ = pd.Series(y, index=X["Crop"].to_numpy()).groupby(level=0).mean().to_dict()
        self.global_ = float(np.mean(y))
        return self

    def predict(self, X):
        return np.array([self.means_.get(c, self.global_) for c in X["Crop"]], float)


def _preprocessor(scale: bool) -> ColumnTransformer:
    try:
        ohe = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    except TypeError:  # scikit-learn < 1.2
        ohe = OneHotEncoder(handle_unknown="ignore", sparse=False)
    return ColumnTransformer([
        ("num", StandardScaler() if scale else "passthrough", C.NUMERIC_FEATURES),
        ("cat", ohe, C.CATEGORICAL_FEATURES),
    ])


def _log_target(estimator, scale: bool):
    pipe = Pipeline([("prep", _preprocessor(scale)), ("model", estimator)])
    return TransformedTargetRegressor(regressor=pipe, func=np.log, inverse_func=np.exp)


def make_models() -> dict:
    rs = C.RANDOM_STATE
    return {
        "Crop-average baseline": CropAverageBaseline(),
        "Linear Regression": _log_target(LinearRegression(), scale=True),
        "Decision Tree": _log_target(DecisionTreeRegressor(max_depth=6, min_samples_leaf=4, random_state=rs), False),
        "Random Forest": _log_target(RandomForestRegressor(n_estimators=300, min_samples_leaf=2,
                                                           random_state=rs, n_jobs=-1), False),
        "Gradient Boosting": _log_target(GradientBoostingRegressor(n_estimators=300, learning_rate=0.03,
                                                                   max_depth=2, subsample=0.8,
                                                                   random_state=rs), False),
    }


def _scores(y_true, y_pred, crops) -> dict:
    """Standard metrics plus a within-crop R².

    Plain R² looks near-perfect here only because potato (~21 t/ha) and mustard
    (~1.3 t/ha) differ so much. Within-crop R² measures how much of the
    year-to-year / district-to-district variation *inside* each crop is explained,
    which is the honest test of the weather signal.
    """
    y_true = np.asarray(y_true, float)
    y_pred = np.asarray(y_pred, float)
    crop_mean = pd.Series(y_true).groupby(np.asarray(crops)).transform("mean").to_numpy()
    ss_within = np.sum((y_true - crop_mean) ** 2)
    mse = mean_squared_error(y_true, y_pred)
    return {
        "MAE": float(mean_absolute_error(y_true, y_pred)),
        "RMSE": float(np.sqrt(mse)),
        "R2": float(r2_score(y_true, y_pred)),
        "R2_within_crop": float(1 - np.sum((y_true - y_pred) ** 2) / ss_within) if ss_within > 0 else float("nan"),
        "MAPE": float(np.mean(np.abs(y_pred - y_true) / y_true) * 100),
    }


def train_all(verbose: bool = True) -> dict:
    t0 = time.time()
    df, report = build_dataset()
    lookups = build_lookups(df)
    X, y = df[C.FEATURES], df[C.TARGET].to_numpy(float)
    crops = df["Crop"].to_numpy()

    cv = RepeatedKFold(n_splits=5, n_repeats=3, random_state=C.RANDOM_STATE)
    splits = list(cv.split(X))
    models = make_models()

    cv_rows, holdout_rows, oof_all, intervals = [], [], {}, {}
    train_mask = (df["Year"] < C.HOLDOUT_YEAR).to_numpy()

    for name, proto in models.items():
        fold_scores = []
        oof_sum, oof_cnt = np.zeros(len(y)), np.zeros(len(y))
        for tr, te in splits:
            m = clone(proto).fit(X.iloc[tr], y[tr])
            p = m.predict(X.iloc[te])
            fold_scores.append(_scores(y[te], p, crops[te]))
            oof_sum[te] += p
            oof_cnt[te] += 1
        oof = oof_sum / oof_cnt
        oof_all[name] = oof
        fs = pd.DataFrame(fold_scores)
        cv_rows.append({"Model": name,
                        **{k: float(fs[k].mean()) for k in fs},
                        **{f"{k}_std": float(fs[k].std()) for k in fs}})

        # 80% conformal range from absolute out-of-fold log errors, per crop.
        log_err = np.abs(np.log(y) - np.log(oof))
        per_crop = pd.Series(log_err).groupby(df["Crop"].to_numpy()).quantile(0.80).to_dict()
        intervals[name] = {"per_crop": {k: float(v) for k, v in per_crop.items()},
                           "global": float(np.quantile(log_err, 0.80))}

        hm = clone(proto).fit(X[train_mask], y[train_mask])
        holdout_rows.append({"Model": name, **_scores(y[~train_mask], hm.predict(X[~train_mask]), crops[~train_mask])})

    cv_df = pd.DataFrame(cv_rows)
    best_name = cv_df[cv_df["Model"] != "Crop-average baseline"].sort_values("MAPE").iloc[0]["Model"]

    # Out-of-sample permutation importance for the best model (fit ≤2023, score on 2024).
    hm = clone(models[best_name]).fit(X[train_mask], y[train_mask])
    imp = permutation_importance(hm, X[~train_mask], y[~train_mask], n_repeats=15,
                                 random_state=C.RANDOM_STATE, scoring="neg_mean_absolute_percentage_error")
    importance = sorted(
        ({"Feature": f, "Importance": float(m), "Std": float(s)}
         for f, m, s in zip(C.FEATURES, imp.importances_mean, imp.importances_std)),
        key=lambda r: -r["Importance"])

    fitted = {name: clone(proto).fit(X, y) for name, proto in models.items()}

    oof_frame = df[["District", "Crop", "Year", "Season", C.TARGET]].copy()
    for name, pred in oof_all.items():
        oof_frame[name] = pred

    bundle = {
        "models": fitted,
        "best_model": best_name,
        "cv_metrics": cv_rows,
        "holdout_metrics": holdout_rows,
        "intervals": intervals,
        "importance": importance,
        "oof": oof_frame,
        "lookups": lookups,
        "cleaning_report": report,
        "dataset": df,
        "meta": {
            "sklearn_version": sklearn.__version__,
            "data_fingerprint": data_fingerprint(),
            "trained_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "train_seconds": round(time.time() - t0, 1),
            "cv": "Repeated 5-fold CV (3 repeats)",
            "holdout_year": C.HOLDOUT_YEAR,
            "n_records": int(len(df)),
        },
    }

    try:  # saving is a cache; the app still works on read-only hosts
        C.MODEL_DIR.mkdir(parents=True, exist_ok=True)
        joblib.dump(bundle, C.BUNDLE_PATH, compress=3)
        df.to_csv(C.PROCESSED_PATH, index=False)
        C.METRICS_PATH.write_text(json.dumps(
            {"best_model": best_name, "cross_validation": cv_rows, "holdout_2024": holdout_rows,
             "cleaning_report": report, "meta": bundle["meta"]}, indent=2), encoding="utf-8")
    except OSError as exc:
        print(f"Warning: could not save model files ({exc}); continuing in memory.")

    if verbose:
        print(f"Clean dataset: {len(df)} rows  |  cleaning: {report}")
        print("\nCross-validation (mean of 15 folds):")
        print(cv_df[["Model", "MAE", "RMSE", "R2", "R2_within_crop", "MAPE"]].round(4).to_string(index=False))
        print(f"\nTemporal hold-out (test year {C.HOLDOUT_YEAR}):")
        print(pd.DataFrame(holdout_rows).round(4).to_string(index=False))
        print(f"\nBest model: {best_name}   ({bundle['meta']['train_seconds']}s)")
        print(f"Saved: {C.BUNDLE_PATH}")
    return bundle


def bundle_is_current(bundle: dict) -> bool:
    meta = bundle.get("meta", {})
    return (meta.get("sklearn_version") == sklearn.__version__
            and meta.get("data_fingerprint") == data_fingerprint())


def load_or_train() -> dict:
    """Load the saved bundle; retrain if missing, unreadable, or built with another sklearn/data version."""
    if C.BUNDLE_PATH.exists():
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")  # version-mismatch warnings: we retrain below anyway
                bundle = joblib.load(C.BUNDLE_PATH)
            if bundle_is_current(bundle):
                return bundle
        except Exception:  # pickle from another version, partial file, etc.
            pass
    return train_all(verbose=False)


def make_input(district: str, crop: str, rainfall: float, temperature: float,
               humidity: float, area_ha: float, year: int) -> pd.DataFrame:
    return pd.DataFrame([{
        "Rainfall_mm": float(rainfall), "Avg_Temperature_C": float(temperature),
        "Humidity_percent": float(humidity), "Area_hectare": float(area_ha),
        "Year": int(year), "Crop": crop, "District": district,
    }])[C.FEATURES]


def predict_yield(bundle: dict, model_name: str, frame: pd.DataFrame) -> pd.DataFrame:
    """Predict yield with an 80% range. Returns columns: pred, low, high."""
    model = bundle["models"][model_name]
    pred = np.clip(model.predict(frame[C.FEATURES]), 0, None)
    iv = bundle["intervals"][model_name]
    width = np.array([iv["per_crop"].get(c, iv["global"]) for c in frame["Crop"]])
    return pd.DataFrame({"pred": pred, "low": pred * np.exp(-width), "high": pred * np.exp(width)},
                        index=frame.index)


def training_area(bundle: dict) -> float:
    """Median district-level crop area in the training data. Farm-size inputs are
    district-scale in the dataset, so the model is queried at this typical area and
    the result is applied per hectare to the user's own farm."""
    return float(bundle["dataset"]["Area_hectare"].median())
