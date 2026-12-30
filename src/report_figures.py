from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

FEATURES_PATH = Path("data/features/countries_features.csv")
PREDICTIONS_PATH = Path("data/model/predictions.csv")
MODEL_PATH = Path("data/model/model.joblib")
FIG_DIR = Path("report/figures")

BLUE = "#257de0"
ORANGE = "#f47230"
RED = "#ec4647"
GRAY = "#9c9c9c"
TEXT = "#191919"
SIZES = ["Small", "Medium", "Large", "Very Large"]

plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": "#cccccc", "axes.labelcolor": TEXT, "xtick.color": TEXT,
    "ytick.color": TEXT, "axes.grid": True, "grid.color": "#ececec", "axes.axisbelow": True,
    "axes.spines.top": False, "axes.spines.right": False,
})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIG_DIR / name, dpi=200)
    plt.close(fig)
    print(f"saved {FIG_DIR / name}")


def plot_actual_vs_predicted(pred):
    fig, ax = plt.subplots(figsize=(6.4, 4.6))
    for split, color, label in [("train", BLUE, "Train (201)"), ("test", ORANGE, "Test (51)")]:
        part = pred[pred["split"] == split]
        ax.scatter(part["population"], part["predicted_population"], s=28, color=color,
                   edgecolor="white", linewidth=0.6, label=label)
    line = np.array([10, 2e9])
    ax.plot(line, line, color=GRAY, linestyle="--", linewidth=1.5, label="Perfect prediction")
    ax.plot(line, line * 2, color=GRAY, linestyle=":", linewidth=1.2, label="2× off")
    ax.plot(line, line / 2, color=GRAY, linestyle=":", linewidth=1.2)
    labels = {"Bangladesh": (4e8, 2e6), "Japan": (4e8, 4e5), "Laos": (3e5, 3e8)}
    for name, position in labels.items():
        row = pred[pred["name"] == name].iloc[0]
        ax.annotate(name, (row["population"], row["predicted_population"]), xytext=position, fontsize=8,
                    color=TEXT, ha="center", arrowprops=dict(arrowstyle="-", color=TEXT, linewidth=0.7))
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Real population (log scale)")
    ax.set_ylabel("Predicted population (log scale)")
    ax.legend(frameon=False, loc="upper left")
    save(fig, "model_actual_vs_predicted.png")


def plot_coefficients(model):
    coef = pd.Series(model.coef_, index=model.feature_names_in_).sort_values()
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    colors = [BLUE if c >= 0 else RED for c in coef]
    ax.barh(coef.index, coef.values, color=colors, height=0.6)
    for i, c in enumerate(coef):
        ax.text(c + (0.05 if c >= 0 else -0.05), i, f"{c:+.3f}", va="center",
                ha="left" if c >= 0 else "right", fontsize=8, color=TEXT)
    ax.axvline(0, color=GRAY, linewidth=1)
    ax.set_xlim(coef.min() - 0.6, coef.max() + 0.5)
    ax.set_xlabel("Coefficient (change in log10 population)")
    ax.grid(axis="y", visible=False)
    save(fig, "model_coefficients.png")


def plot_region_box(df):
    data = df[df["population"] > 0]
    order = data.groupby("region")["population"].median().sort_values().index.tolist()
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    groups = [data.loc[data["region"] == r, "population"] for r in order]
    ax.boxplot(groups, orientation="horizontal", tick_labels=order, widths=0.55, patch_artist=True,
               showfliers=False, boxprops=dict(facecolor="#cce3fd", edgecolor=BLUE),
               medianprops=dict(color=BLUE, linewidth=2), whiskerprops=dict(color=BLUE),
               capprops=dict(color=BLUE))
    for i, values in enumerate(groups, start=1):
        jitter = np.linspace(-0.18, 0.18, len(values))
        ax.scatter(values, np.full(len(values), i) + jitter, s=9, color=BLUE, alpha=0.45, linewidth=0)
    ax.set_xscale("log")
    ax.set_xlabel("Population (log scale)")
    ax.grid(axis="y", visible=False)
    save(fig, "population_by_region.png")


def plot_yes_no(df):
    rows = []
    for label, column in [("Has a land border", "has_land_border"), ("Multilingual", "is_multilingual")]:
        rows.append((label, df.loc[df[column], "population"].median(), df.loc[~df[column], "population"].median()))
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    x = np.arange(len(rows))
    yes = ax.bar(x - 0.2, [r[1] for r in rows], width=0.38, color=BLUE, label="Yes")
    no = ax.bar(x + 0.2, [r[2] for r in rows], width=0.38, color=ORANGE, label="No")
    for bars in (yes, no):
        for bar in bars:
            value = bar.get_height()
            text = f"{value / 1e6:.1f}M" if value >= 1e6 else f"{value / 1e3:.0f}k"
            ax.text(bar.get_x() + bar.get_width() / 2, value * 1.15, text, ha="center", fontsize=8, color=TEXT)
    ax.set_yscale("log")
    ax.set_ylim(1e4, 1e8)
    ax.set_xticks(x, [r[0] for r in rows])
    ax.set_ylabel("Median population (log scale)")
    ax.legend(frameon=False)
    ax.grid(axis="x", visible=False)
    save(fig, "median_population_yes_no.png")


def plot_size_matrix(pred):
    test = pred[pred["split"] == "test"]
    bins = [-1, 1_000_000, 10_000_000, 100_000_000, 2_000_000_000]
    real = pd.cut(test["population"], bins=bins, labels=SIZES)
    guess = pd.cut(test["predicted_population"], bins=bins, labels=SIZES)
    matrix = pd.crosstab(real, guess, dropna=False).reindex(index=SIZES, columns=SIZES, fill_value=0)
    fig, ax = plt.subplots(figsize=(4.6, 3.6))
    ax.imshow(matrix.values, cmap="Blues", vmin=0, vmax=matrix.values.max() * 1.3)
    for i in range(len(SIZES)):
        for j in range(len(SIZES)):
            value = matrix.values[i, j]
            ax.text(j, i, value, ha="center", va="center", color="white" if value > 12 else TEXT, fontsize=11)
    ax.set_xticks(range(len(SIZES)), SIZES)
    ax.set_yticks(range(len(SIZES)), SIZES)
    ax.set_xlabel("Predicted size group")
    ax.set_ylabel("Real size group")
    ax.grid(False)
    save(fig, "model_size_groups.png")
    return matrix


if __name__ == "__main__":
    df = pd.read_csv(FEATURES_PATH, keep_default_na=False, na_values=[""])
    pred = pd.read_csv(PREDICTIONS_PATH, keep_default_na=False, na_values=[""])
    model = joblib.load(MODEL_PATH)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    plot_actual_vs_predicted(pred)
    plot_coefficients(model)
    plot_region_box(df)
    plot_yes_no(df)
    print(plot_size_matrix(pred))
