from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FLAT_FILE = PROJECT_ROOT / "data" / "interim" / "countries_flat.csv"
CLEAN_FILE = PROJECT_ROOT / "data" / "clean" / "countries_clean.csv"

LIST_COLUMNS = {
    "capital": ("capital_count", "No capital"),
    "languages": ("language_count", "No languages"),
    "currencies": ("currency_count", "No currency"),
    "borders": ("border_count", "No borders"),
}


TEXT_COLUMNS = ["name", "alpha_2", "alpha_3", "region", "subregion",
                "capital", "languages", "currencies", "borders"]


def strip_text(df):
    for col in TEXT_COLUMNS:
        df[col] = df[col].str.strip()
    return df


def flag_iso_codes(df):
    df["has_iso_code"] = df["alpha_2"].notna() & df["alpha_3"].notna()
    return df


def fill_subregion(df):
    df["subregion_filled"] = df["subregion"].isna()
    df["subregion"] = df["subregion"].fillna(df["region"])
    return df


def fill_list_columns(df):
    for col, (_, label) in LIST_COLUMNS.items():
        df[col] = df[col].fillna(label)
    return df


def add_density(df):
    df["is_uninhabited"] = df["population"] == 0
    df["density_per_km2"] = (df["population"] / df["area_km2"]).round(2)
    return df


def iqr_bounds(s):
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    return q1 - 1.5 * iqr, q3 + 1.5 * iqr


def flag_outliers(df):
    for col, flag in [("population", "pop_outlier_iqr"), ("area_km2", "area_outlier_iqr")]:
        low, high = iqr_bounds(df[col])
        df[flag] = (df[col] < low) | (df[col] > high)
        print(f"{col}: IQR bounds {low:,.0f} to {high:,.0f}, flagged {int(df[flag].sum())} rows")
    return df


def check(df, n_rows):
    assert len(df) == n_rows, "rows were lost"
    assert df["name"].is_unique, "duplicate country names"
    assert df["alpha_3"].dropna().is_unique, "duplicate alpha_3 codes"
    assert df["alpha_2"].dropna().is_unique, "duplicate alpha_2 codes"
    assert (df.loc[~df["has_iso_code"], "name"].tolist()
            == ["Abkhazia", "Northern Cyprus", "Somaliland", "South Ossetia"]), "unexpected missing ISO codes"
    assert (df.loc[df["name"] == "Namibia", "alpha_2"] == "NA").all(), "Namibia code lost"
    assert (df["population"] >= 0).all(), "negative population"
    assert (df["area_km2"] > 0).all(), "area must be positive"
    for col in ["region", "subregion"] + list(LIST_COLUMNS):
        assert df[col].notna().all(), f"{col} still has missing values"
    for col, (count_col, label) in LIST_COLUMNS.items():
        assert ((df[col] == label) == (df[count_col] == 0)).all(), f"{col} label does not match {count_col}"
        real = df[col] != label
        assert (df.loc[real, col].str.split("; ").str.len() == df.loc[real, count_col]).all(), f"{col} items do not match {count_col}"


if __name__ == "__main__":
    df = pd.read_csv(FLAT_FILE, keep_default_na=False, na_values=[""])
    n_rows = len(df)
    missing_before = df.isna().sum()

    df = strip_text(df)
    df = flag_iso_codes(df)
    df = fill_subregion(df)
    df = fill_list_columns(df)
    df = add_density(df)
    df = flag_outliers(df)
    check(df, n_rows)

    CLEAN_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN_FILE, index=False, encoding="utf-8")

    missing = pd.DataFrame({"before": missing_before, "after": df.isna().sum()}).fillna(0).astype(int)
    print(f"Saved {len(df)} rows, {df.shape[1]} columns -> {CLEAN_FILE.relative_to(PROJECT_ROOT)}")
    print(missing[(missing["before"] > 0) | (missing["after"] > 0)])
    print(f"subregion filled from region: {int(df['subregion_filled'].sum())} rows")
    print(f"no ISO code (kept empty):     {int((~df['has_iso_code']).sum())} rows")
    print(f"uninhabited (population 0):   {int(df['is_uninhabited'].sum())} rows")
