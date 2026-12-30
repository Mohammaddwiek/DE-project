# Step 7 - Feature engineering

**Date:** 2026-12-30
**Script:** `src/features.py` (pandas + numpy)
**Input:** `data/clean/countries_clean.csv`, plus latitude from `data/raw/countries_raw.json`
**Output:** `data/features/countries_features.csv` (254 rows × 28 columns)

## What was done
1. Read the clean table from Milestone 1 (with `keep_default_na=False, na_values=[""]`, so Namibia's `"NA"` stays).
2. **`load_latitude`** takes each country's latitude from the raw JSON with `pd.json_normalize`. It is joined on `name` with `validate="one_to_one"`, so a duplicate name would stop the script.
3. **`add_features`** creates the new columns.

## New features
| Feature | How it is calculated | Why |
|---|---|---|
| `latitude` | `coordinates.lat` from the raw JSON | Needed for the next feature, and for the map |
| `log_area` | `log10(area_km2)` | Area is very skewed (skew 5.9). Each step of 1 means 10× bigger. |
| `distance_from_equator` | Absolute value of latitude | North and south count the same: 0 = equator, 90 = pole |
| `is_multilingual` | `language_count > 1` | More than one official language |
| `has_land_border` | `border_count > 0` | False for islands and places without land neighbours |
| `population_size` | `pd.cut` of population into 4 groups | Makes a number readable as a category |
| `region_population_share` | Population / total population of its region × 100 | The weight of a country inside its region |

`density_per_km2` and the count columns already exist from Milestone 1.

### `population_size` groups
| Group | Population | Countries |
|---|---|---|
| Small | up to 1 million | 93 |
| Medium | 1–10 million | 66 |
| Large | 10–100 million | 79 |
| Very Large | over 100 million | 16 |

The lowest bin edge is −1, not 0, because `pd.cut` leaves out the left edge. With 0, the 2 uninhabited islands (population 0) would get no group.

## Results worth knowing
- **Places with a land border are much bigger:** median population 10.7 million (168 places) against 102 thousand without one (86 places, mostly small islands).
- **Being multilingual says nothing on its own:** the median is about 5 million in both groups.
- `region_population_share`: the US holds 32.6% of the Americas, India 30.1% of Asia and Australia 58% of Oceania. **Antarctica shows 75%**, which is technically correct but means little: the whole Antarctic region has only about 1,700 people, and 1,300 of them are in Antarctica.

## How to reproduce
```
python src/features.py
```
Run from the project folder, because the paths are relative.
