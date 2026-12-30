import json
from pathlib import Path

import numpy as np
import pandas as pd

CLEAN_PATH = Path("data/clean/countries_clean.csv")
RAW_PATH = Path("data/raw/countries_raw.json")
FEATURES_PATH = Path("data/features/countries_features.csv")


def load_latitude():
    with open(RAW_PATH, encoding="utf-8") as f:
        raw = pd.json_normalize(json.load(f))
    latitude = raw[["names.common", "coordinates.lat"]]
    latitude.columns = ["name", "latitude"]
    return latitude


def add_features(df):
    df["log_area"] = np.log10(df["area_km2"]).round(4)
    df["distance_from_equator"] = df["latitude"].abs()
    df["is_multilingual"] = df["language_count"] > 1
    df["has_land_border"] = df["border_count"] > 0
    df["population_size"] = pd.cut(df["population"],
                                   bins=[-1, 1_000_000, 10_000_000, 100_000_000, 2_000_000_000],
                                   labels=["Small", "Medium", "Large", "Very Large"])
    region_total = df.groupby("region")["population"].transform("sum")
    df["region_population_share"] = (df["population"] / region_total * 100).round(4)
    return df


if __name__ == "__main__":
    df = pd.read_csv(CLEAN_PATH, keep_default_na=False, na_values=[""])
    df = df.merge(load_latitude(), on="name", how="left", validate="one_to_one")

    df = add_features(df)

    FEATURES_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(FEATURES_PATH, index=False, encoding="utf-8")

    print(f"Saved {len(df)} rows, {df.shape[1]} columns -> {FEATURES_PATH}")
    print(df["population_size"].value_counts())
