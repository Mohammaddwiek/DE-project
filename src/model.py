from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

FEATURES_PATH = Path("data/features/countries_features.csv")
PREDICTIONS_PATH = Path("data/model/predictions.csv")
MODEL_PATH = Path("data/model/model.joblib")

FEATURES = ["log_area", "distance_from_equator", "is_multilingual", "border_count", "region"]


if __name__ == "__main__":
    df = pd.read_csv(FEATURES_PATH, keep_default_na=False, na_values=[""])
    df = df[df["population"] > 0]

    X = pd.get_dummies(df[FEATURES], columns=["region"])
    y = np.log10(df["population"])
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=1)

    model = LinearRegression()
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    baseline = np.full(len(y_test), y_train.mean())

    print(f"Train: {len(X_train)} rows, Test: {len(X_test)} rows")
    print(f"R2:  {r2_score(y_test, y_pred):.3f}")
    print(f"MAE: {mean_absolute_error(y_test, y_pred):.3f}")
    print(f"Baseline MAE (always the average): {mean_absolute_error(y_test, baseline):.3f}")
    print(pd.Series(model.coef_, index=X.columns).round(3))

    result = df[["name", "alpha_3", "region", "population"]].copy()
    result["predicted_population"] = (10 ** model.predict(X)).round()
    result["split"] = np.where(result.index.isin(X_test.index), "test", "train")

    PREDICTIONS_PATH.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(PREDICTIONS_PATH, index=False, encoding="utf-8")
    joblib.dump(model, MODEL_PATH)
    print(f"Saved {len(result)} predictions -> {PREDICTIONS_PATH}")
