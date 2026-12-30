# Step 9 - Interactive dashboard

**Date:** 2026-12-30
**Script:** `src/dashboard.py` (Streamlit + plotly)
**Input:** `data/features/countries_features.csv`, `data/model/predictions.csv`, `data/model/model.joblib`
**Run:** `streamlit run src/dashboard.py` from the project folder, then open <http://localhost:8501>

## Layout
| Part | What it shows |
|---|---|
| Sidebar | Filters: region, population size, smallest area. They apply to the Overview, Charts and Model tabs. |
| Overview | 4 key numbers. A **world map** coloured by one of 7 measures, including the model error. A **searchable country table** with a CSV download. |
| Charts | 4 interactive charts: 1) area vs population with a region highlight, 2) population by region, 3) top 10 by a chosen measure, 4) median population for the yes/no features |
| Model | Test scores (R², typical miss, within 2×). **Real vs predicted** chart (train and test). Coefficients. **Pick a country** (real vs predicted). **Try your own country**: a form that estimates the population of an imaginary country. |
| Data & ethics | Sources, feature descriptions and the ethics paragraph |

## Design choices
| Choice | Reason |
|---|---|
| Blue as the main colour, orange as the second | Readable for colour-blind viewers. Region is shown by highlighting one region against grey, so 6 colours never have to be told apart. |
| Log scales for population and area | The same skew as in step 6 |
| Countries without an ISO code | They cannot be placed on the map. The page says so, and they stay in the table. |
| The model is loaded, not trained, in the dashboard | `model.joblib` comes from `src/model.py`, so the dashboard always shows exactly the model from step 8 |
| Light theme | Set in `.streamlit/config.toml` |

## Verification
- Every tab, filter, picker and the form were run with Streamlit's test runner: no errors.
- An empty filter shows a message instead of crashing.
- Jordan's real values in the form give 11,753,886, against 11,754,696 from the model directly. The difference comes from `log_area` being rounded to 4 decimals.
- Screenshots of every tab are in `report/screenshots/`.
