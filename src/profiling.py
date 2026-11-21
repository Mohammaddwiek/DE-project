from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FLAT_FILE = PROJECT_ROOT / "data" / "interim" / "countries_flat.csv"
OUTPUT_DIR = PROJECT_ROOT / "report" / "profiling"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(FLAT_FILE, keep_default_na=False, na_values=[""])

print("Shape:", df.shape)
print("Namibia alpha_2:", df.loc[df["name"] == "Namibia", "alpha_2"].item())

count_cols = [c for c in df.columns if c.endswith("_count")]
int_cols = ["population"] + count_cols
float_cols = ["area_km2"]
text_cols = [c for c in df.columns if c not in int_cols + float_cols]
missing = pd.DataFrame({
    "missing_count": df.isna().sum(),
    "missing_pct": (df.isna().mean() * 100).round(2),
})
missing.to_csv(OUTPUT_DIR / "missing_values.csv")
print(missing.sort_values("missing_count", ascending=False).head(10))
for col in missing[missing["missing_count"] > 0].index:
    print(f"\n{col} ({missing.loc[col, 'missing_count']} missing):")
    print(df[df[col].isna()]["name"].tolist())
no_borders = df["borders"].isna()
print("borders missing:", no_borders.sum())
print("border_count == 0:", (df["border_count"] == 0).sum())
print("same rows:", (no_borders == (df["border_count"] == 0)).all())

dup_names = df[df["name"].duplicated(keep=False)]
dup_codes = df[df["alpha_3"].notna() & df["alpha_3"].duplicated(keep=False)]

print("duplicate names:", len(dup_names))
print(dup_names[["name", "alpha_3"]])
print("duplicate alpha_3:", len(dup_codes))
print(dup_codes[["name", "alpha_3"]])

print("negative population:", (df["population"] < 0).sum())
print("negative area:", (df["area_km2"] < 0).sum())
print("zero population:", (df["population"] == 0).sum())
print("zero area:", (df["area_km2"] == 0).sum())

df[df["population"] == 0][["name", "region", "population", "area_km2"]]

num_cols = ["population", "area_km2"] + count_cols
summary = df[num_cols].describe()
summary.to_csv(OUTPUT_DIR / "summary_stats.csv")
summary.round(2)

center = pd.DataFrame({
    "mean": df[["population", "area_km2"]].mean(),
    "median": df[["population", "area_km2"]].median(),
})
center["mean_to_median"] = (center["mean"] / center["median"]).round(2)
center["skew"] = df[["population", "area_km2"]].skew().round(2)
print(center)

region_counts = df["region"].value_counts()
subregion_counts = df["subregion"].value_counts(dropna=False)

region_counts.to_csv(OUTPUT_DIR / "region_counts.csv")
subregion_counts.to_csv(OUTPUT_DIR / "subregion_counts.csv")

print(region_counts)
print(subregion_counts)

region_pop = df.groupby("region")["population"].sum().sort_values(ascending=False)
region_pop.to_csv(OUTPUT_DIR / "population_by_region.csv")
print(region_pop)

def iqr_outliers(s):
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    return low, high, (s < low) | (s > high)


outlier_frames = []

for col in ["population", "area_km2"]:
    low, high, mask = iqr_outliers(df[col])
    print(f"\n{col}: lower={low:,.0f}  upper={high:,.0f}  flagged={mask.sum()}")
    flagged = df.loc[mask, ["name", col]].rename(columns={col: "value"})
    flagged["column"] = col
    flagged["method"] = "iqr"
    outlier_frames.append(flagged)
    print(flagged.sort_values("value", ascending=False).head(10))

outliers = pd.concat(outlier_frames, ignore_index=True)
outliers.to_csv(OUTPUT_DIR / "outliers.csv", index=False)

