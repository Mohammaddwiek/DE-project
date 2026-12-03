from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEAN_FILE = PROJECT_ROOT / "data" / "clean" / "countries_clean.csv"
FIG_DIR = PROJECT_ROOT / "figures"

REGIONS = ["Africa", "Americas", "Asia", "Europe", "Oceania", "Antarctic"]
PALETTE = dict(zip(REGIONS, sns.color_palette("deep", len(REGIONS))))

sns.set_theme(style="darkgrid")


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIG_DIR / name, dpi=150)
    plt.close(fig)
    print(f"saved figures/{name}")


def plot_population_hist(df):
    data = df[df["population"] > 0]
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.histplot(data=data, x="population", bins=30, log_scale=True, kde=True, ax=ax)
    ax.axvline(data["population"].median(), color="black", linestyle="--", linewidth=1,
               label=f"median = {data['population'].median():,.0f}")
    ax.set_title("Distribution of Country Population (log scale)")
    ax.set_xlabel("Population (log scale)")
    ax.set_ylabel("Number of countries")
    ax.legend()
    save(fig, "01_population_histogram.png")


def plot_region_bar(df):
    order = df["region"].value_counts().index
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.countplot(data=df, x="region", hue="region", order=order, palette=PALETTE, legend=False, ax=ax)
    for container in ax.containers:
        ax.bar_label(container)
    ax.set_title("Number of Countries and Territories per Region")
    ax.set_xlabel("Region")
    ax.set_ylabel("Count")
    save(fig, "02_region_bar_chart.png")


def plot_top_density_bar(df, n=10):
    top = df[~df["is_uninhabited"]].nlargest(n, "density_per_km2")
    fig, ax = plt.subplots(figsize=(9, 6))
    sns.barplot(data=top, x="density_per_km2", y="name", hue="region", palette=PALETTE, dodge=False, ax=ax)
    ax.set_title(f"Top {n} Most Densely Populated Countries and Territories")
    ax.xaxis.set_major_formatter("{x:,.0f}")
    ax.set_xlabel("People per km²")
    ax.set_ylabel("")
    ax.legend(title="Region")
    save(fig, "03_top_density_bar_chart.png")


def plot_area_population_scatter(df):
    data = df[~df["is_uninhabited"]]
    fig, ax = plt.subplots(figsize=(9, 6))
    sns.scatterplot(data=data, x="area_km2", y="population", hue="region", hue_order=REGIONS,
                    palette=PALETTE, ax=ax)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_title("Area vs Population (log-log)")
    ax.set_xlabel("Area in km² (log scale)")
    ax.set_ylabel("Population (log scale)")
    ax.legend(title="Region")
    save(fig, "04_area_population_scatter.png")


def plot_language_diversity_bar(df):
    languages = df.loc[df["language_count"] > 0, ["region", "languages"]].copy()
    languages["languages"] = languages["languages"].str.split("; ")
    languages = languages.explode("languages")
    distinct = languages.groupby("region")["languages"].nunique().sort_values(ascending=False).reset_index()
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(data=distinct, x="region", y="languages", hue="region", palette=PALETTE, legend=False, ax=ax)
    for container in ax.containers:
        ax.bar_label(container)
    ax.set_title("Number of Distinct Official Languages by Region")
    ax.set_xlabel("Region")
    ax.set_ylabel("Distinct languages")
    save(fig, "05_language_diversity_bar_chart.png")


if __name__ == "__main__":
    df = pd.read_csv(CLEAN_FILE, keep_default_na=False, na_values=[""])
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    plot_population_hist(df)
    plot_region_bar(df)
    plot_top_density_bar(df)
    plot_area_population_scatter(df)
    plot_language_diversity_bar(df)
