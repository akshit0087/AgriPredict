"""Train and evaluate all AgriPredict models from the CSVs in ./data.

Usage:  python train_models.py
Outputs (in ./models): agripredict_bundle.joblib, model_metrics.json, processed_dataset.csv
The Streamlit app also trains automatically on first launch if these files are missing.
"""
from agripredict.modeling import train_all

if __name__ == "__main__":
    train_all(verbose=True)
