# Step 5 - Cleaning

**Date:** 2026-12-03
**Script:** `src/clean.py` (pandas only)
**Input:** `data/interim/countries_flat.csv`
**Output:** `data/clean/countries_clean.csv` (254 rows × 21 columns)

## What was done
Each step is a small function, run in this order:

1. **`strip_text`.** Removes leading and trailing spaces from every text column.
2. **`flag_iso_codes`.** New column `has_iso_code` (True/False). The 4 missing codes stay empty.
3. **`fill_subregion`.** New column `subregion_filled` records which rows were changed. Then the missing subregion is filled with the region.
4. **`fill_list_columns`.** Empty list cells get a clear label: "No capital", "No languages", "No currency", "No borders".
5. **`add_density`.** New columns `is_uninhabited` (population == 0) and `density_per_km2` (population / area, rounded to 2 decimals).
6. **`flag_outliers`.** New columns `pop_outlier_iqr` and `area_outlier_iqr` (IQR, 1.5 × IQR rule).
7. **`check`.** Assertions that stop the script if something went wrong (see Verification).

## Decisions
| Decision | Choice | Reason |
|---|---|---|
| Drop rows? | **No. All 254 rows are kept.** | Every row is a real country or territory. Nothing was a duplicate or an error. |
| Missing ISO codes (4) | Keep them empty + `has_iso_code` flag | These territories really have no ISO code. Making one up would be fake data. The flag lets an analysis filter them out easily. |
| Missing subregion (5) | Fill with the region (`Antarctic`) + `subregion_filled` flag | All 5 are in the Antarctic region, which has no subregions. The region is the most honest value, and the flag shows the value was filled in by us. |
| Empty list cells | A label such as "No borders" | An empty cell here means "none", not "unknown". 86 islands really have no land borders. The label makes this explicit, and `*_count = 0` stays the number to compute with. |
| Population 0 (2 rows) | Keep + `is_uninhabited` flag | Bouvet Island and Heard Island are uninhabited. Their density is 0, which is correct. |
| Outliers | **IQR, flag only, no removal or capping** | The 48 rows flagged by either rule hold **82% of the world's population** and 84% of the land area. Removing them would delete China, India, the US and so on, and every total would be wrong. They are real values, not errors. |
| Density | New column `density_per_km2` | Needed for the density chart. There is no division by zero because every area is > 0 (checked). |
| Namibia `"NA"` | Read with `keep_default_na=False, na_values=[""]` | Otherwise pandas turns Namibia's code into a missing value. |

## Result
```
population: IQR bounds -30,255,841 to 51,018,423, flagged 30 rows
area_km2: IQR bounds -526,536 to 881,400, flagged 35 rows
Saved 254 rows, 21 columns -> data\clean\countries_clean.csv
            before  after
alpha_2          4      4
alpha_3          4      4
borders         86      0
capital          5      0
currencies       3      0
languages        1      0
subregion        5      0
subregion filled from region: 5 rows
no ISO code (kept empty):     4 rows
uninhabited (population 0):   2 rows
```
The only values still missing are the 4 ISO codes, and they are missing on purpose.

### New columns
| Column | Type | Meaning |
|---|---|---|
| `has_iso_code` | bool | False for Abkhazia, Northern Cyprus, Somaliland, South Ossetia |
| `subregion_filled` | bool | True where subregion was filled from region (5 rows) |
| `is_uninhabited` | bool | True where population is 0 (2 rows) |
| `density_per_km2` | float | Population per km² |
| `pop_outlier_iqr` | bool | Population above the IQR upper bound (30 rows) |
| `area_outlier_iqr` | bool | Area above the IQR upper bound (35 rows) |

## Verification
`check()` stops the script with an error if any of these fail:
- Row count is still 254 (no rows lost).
- Country names, `alpha_2` and `alpha_3` codes are unique.
- The only rows without an ISO code are exactly the 4 known territories.
- Namibia still has `alpha_2 == "NA"`.
- Population is ≥ 0, and area is > 0.
- `region`, `subregion` and the 4 list columns have no missing values left.
- Every label matches its count column ("No borders" ⇔ `border_count == 0`), and for real values the number of `"; "`-separated items equals the count column.

## How to reproduce
```
python src/clean.py
```
