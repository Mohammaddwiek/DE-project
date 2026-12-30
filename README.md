# DE-project – REST Countries Data Pipeline

A data engineering project by **Mohammad Dwiek** and **Maen Hirzallah**.

We download data about every country and territory from the [REST Countries API](https://restcountries.com) (v5), flatten the nested JSON into a table, profile and clean it, and visualize the results. Milestone 2 adds engineered features, a baseline model that predicts population, an interactive Streamlit dashboard and a final report ([report/final_report.pdf](report/final_report.pdf)).

## Pipeline

```
REST Countries API (v5)
        │  src/extract.py
        ▼
data/raw/countries_raw.json            254 records, untouched API response
        │  src/flatten.py
        ▼
data/interim/countries_flat.csv        254 rows × 15 columns, one row per country
        │  src/profiling.py  ──►  report/profiling/   (quality report, read-only)
        │  src/clean.py
        ▼
data/clean/countries_clean.csv         254 rows × 21 columns
        │  src/visualize.py  ──►  figures/   (5 charts)
        │  src/features.py
        ▼
data/features/countries_features.csv   254 rows × 28 columns
        │  src/model.py
        ▼
data/model/predictions.csv + model.joblib
        │  src/report_figures.py  ──►  report/figures/
        │  src/dashboard.py       ──►  interactive dashboard
        ▼
report/final_report.pdf
```

| Step | Script | What it does | Log |
|---|---|---|---|
| 2 | `src/extract.py` | Downloads all countries (3 pages of 100) and saves the raw JSON plus download metadata | [02-extraction](what-is-done/02-extraction.md) |
| 3 | `src/flatten.py` | Keeps the needed fields and flattens nested dicts and lists into one row per country | [03-flattening](what-is-done/03-flattening.md) |
| 4 | `src/profiling.py` | Missing values, duplicates, summary statistics, region counts and IQR outliers | [04-profiling](what-is-done/04-profiling.md) |
| 5 | `src/clean.py` | Fills or labels missing values, adds flags and density, checks the result | [05-cleaning](what-is-done/05-cleaning.md) |
| 6 | `src/visualize.py` | Creates the 5 charts | [06-visualization](what-is-done/06-visualization.md) |
| 7 | `src/features.py` | Adds latitude and 6 engineered features | [07-features](what-is-done/07-features.md) |
| 8 | `src/model.py` | Linear regression that predicts log10(population), 80/20 train/test split | [08-model](what-is-done/08-model.md) |
| 9 | `src/dashboard.py` | Interactive Streamlit dashboard: map, table, 4 charts, model output | [09-dashboard](what-is-done/09-dashboard.md) |
| 10 | `src/report_figures.py`, `report/final_report.html` | Report figures and the final PDF report | [10-report](what-is-done/10-report.md) |

## Project structure

```
DE-project/
├── src/                 pipeline scripts (run them in order)
├── data/
│   ├── raw/             untouched API response + extraction metadata
│   ├── interim/         subset JSON and flat CSV
│   ├── clean/           final clean CSV
│   ├── features/        clean data + engineered features
│   └── model/           predictions and the saved model
├── report/              final report (PDF + HTML), report figures, dashboard screenshots
├── report/profiling/    profiling tables (CSV) and charts
├── figures/             final visualizations
├── what-is-done/        a log per step: what was done, decisions, results
├── ai-logs/milestone1/  AI usage transcripts and index
├── requirements.txt
└── .env.example         template for the API key
```

## How to run

**Requirements:** Python 3.10+

1. Install the dependencies:
   ```
   pip install -r requirements.txt
   ```
2. **Only needed to download fresh data.** Get a free API key at <https://restcountries.com/sign-up>, copy `.env.example` to `.env` and paste the key in:
   ```
   RESTCOUNTRIES_API_KEY=your-key-here
   ```
   `.env` is in `.gitignore` and must never be committed.
3. Run the scripts in order from the project root:
   ```
   python src/extract.py        # skipped if data/raw/countries_raw.json already exists; use --force to re-download
   python src/flatten.py
   python src/profiling.py
   python src/clean.py
   python src/visualize.py
   python src/features.py
   python src/model.py
   python src/report_figures.py
   streamlit run src/dashboard.py
   ```
   The dashboard opens at <http://localhost:8501>. Its world map loads the country shapes from the internet.

The raw snapshot is included in the repo, so you can start at `flatten.py` without an API key. Every result in the logs comes from this snapshot.

> **Important when reading the CSVs:** use `pd.read_csv(path, keep_default_na=False, na_values=[""])`. Plain `read_csv` turns Namibia's country code `"NA"` into a missing value.

## Clean data dictionary

`data/clean/countries_clean.csv`, one row per country or territory:

| Column | Type | Description |
|---|---|---|
| `name` | text | Common name |
| `alpha_2` | text | ISO 3166-1 alpha-2 code (empty for 4 disputed territories) |
| `alpha_3` | text | ISO 3166-1 alpha-3 code (empty for the same 4) |
| `region` | text | Africa, Americas, Asia, Europe, Oceania, Antarctic |
| `subregion` | text | e.g. Western Asia. Filled from `region` for the 5 Antarctic entries. |
| `population` | int | Population (0 for 2 uninhabited islands) |
| `area_km2` | float | Area in km² |
| `capital` | text | Capital(s), separated by `"; "`, or "No capital" |
| `capital_count` | int | Number of capitals |
| `languages` | text | Official language names, separated by `"; "`, or "No languages" |
| `language_count` | int | Number of official languages |
| `currencies` | text | Currency codes, separated by `"; "`, or "No currency" |
| `currency_count` | int | Number of currencies |
| `borders` | text | Neighbouring countries' alpha-3 codes, separated by `"; "`, or "No borders" |
| `border_count` | int | Number of land borders |
| `has_iso_code` | bool | False if the ISO codes are missing |
| `subregion_filled` | bool | True if `subregion` was filled from `region` |
| `is_uninhabited` | bool | True if population is 0 |
| `density_per_km2` | float | Population per km² |
| `pop_outlier_iqr` | bool | Population above the IQR upper bound (flagged, not removed) |
| `area_outlier_iqr` | bool | Area above the IQR upper bound (flagged, not removed) |

## Visualizations

| | |
|---|---|
| ![Population distribution](figures/01_population_histogram.png) | ![Countries per region](figures/02_region_bar_chart.png) |
| ![Top density](figures/03_top_density_bar_chart.png) | ![Area vs population](figures/04_area_population_scatter.png) |
| ![Language diversity](figures/05_language_diversity_bar_chart.png) | |

Each chart is explained in [what-is-done/06-visualization.md](what-is-done/06-visualization.md).

## Milestone 2: features, model and dashboard

**Engineered features** (`data/features/countries_features.csv`):

| Column | Description |
|---|---|
| `latitude` | Latitude from the raw JSON |
| `log_area` | log10 of the area in km² |
| `distance_from_equator` | Absolute latitude (0 = equator, 90 = pole) |
| `is_multilingual` | More than one official language |
| `has_land_border` | At least one land neighbour |
| `population_size` | Small (<1M), Medium (1–10M), Large (10–100M), Very Large (>100M) |
| `region_population_share` | Percent of its region's population |

**Model:** linear regression on log10(population) with `log_area`, `distance_from_equator`, `is_multilingual`, `border_count` and region. Test set (51 countries): **R² 0.89**, typical miss ×2.5. The mean R² over 50 different splits is 0.84.

**Dashboard:** `streamlit run src/dashboard.py`. It has four tabs: an overview with a map and a searchable table, four interactive charts, the model (real vs predicted, coefficients, a country picker and an own-values form), and data & ethics.

## AI usage

We used AI tools (Claude Code) during this project. All transcripts and an index of what each one covers are in [ai-logs/milestone1/](ai-logs/milestone1/README.md).
