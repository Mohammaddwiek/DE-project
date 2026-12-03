# Step 4 - Profiling

**Date:** 2026-12-03
**Script:** `src/profiling.py` (pandas only)
**Input:** `data/interim/countries_flat.csv`
**Output:** `report/profiling/` (CSV tables and charts)

## What was done
We checked the quality and shape of the flat table **before** changing anything. The script only reads the data and writes reports. It never modifies the CSV.

1. **Overview and dtypes.** 254 rows × 15 columns. The CSV is read with `keep_default_na=False, na_values=[""]` so that Namibia's code `"NA"` is not turned into a missing value. This is checked and printed.
2. **Missing values.** Count and percentage per column, plus the names of the rows behind each gap → `missing_values.csv`
3. **Duplicates and impossible values.** Duplicate names and duplicate `alpha_3` codes, negative or zero population and area.
4. **Summary statistics.** `describe()` for the numeric columns, plus mean vs median and skew → `summary_stats.csv`
5. **Categories.** Countries per region and per subregion, and total population per region → `region_counts.csv`, `subregion_counts.csv`, `population_by_region.csv`
6. **Outliers.** The IQR method on `population` and `area_km2` → `outliers.csv`
7. **Charts.** Histograms and box plots of population and area → `population_hist.png`, `population_box.png`, `area_km2_hist.png`, `area_km2_box.png`

## Findings

### Missing values
| Column | Missing | Who / why |
|---|---|---|
| `alpha_2`, `alpha_3` | 4 (1.6%) | Abkhazia, Northern Cyprus, Somaliland, South Ossetia. These are disputed territories with no official ISO code. |
| `subregion` | 5 (2.0%) | Antarctica, Bouvet Island, French Southern and Antarctic Lands, Heard Island, South Georgia (all in region `Antarctic`) |
| `capital` | 5 (2.0%) | Antarctica, Bouvet Island, Heard Island, Macau, US Minor Outlying Islands |
| `currencies` | 3 (1.2%) | Antarctica, Bouvet Island, Heard Island |
| `languages` | 1 (0.4%) | Antarctica |
| `borders` | 86 (33.9%) | **Not missing.** These are islands with no land borders. The 86 rows are exactly the rows where `border_count == 0`. |

### Duplicates and impossible values
- No duplicate country names and no duplicate `alpha_3` codes.
- No negative population or area.
- **2 places have population 0:** Bouvet Island and Heard Island and McDonald Islands. Both are real, uninhabited islands, so this is correct data and not an error.
- No place has an area of 0. The smallest is Vatican City at 0.44 km².

### Distribution (strong right skew)
| Column | Mean | Median | Mean / median | Skew |
|---|---|---|---|---|
| `population` | 31.8 M | 4.9 M | ≈ 6.5 | 9.5 |
| `area_km2` | 592 k | 63 k | ≈ 9.4 | 5.9 |

A few giants (India, China, Russia, Canada and so on) pull the mean far above the median. The median describes a "typical" country better, and charts of these columns need a **log scale**.

### Categories
- Region counts: Africa 60, Americas 56, Europe 54, Asia 52, Oceania 27, Antarctic 5.
- Population by region: Asia 4.75 B, Africa 1.49 B, Americas 1.05 B, Europe 0.74 B, Oceania 48 M, Antarctic 1,732.

### Outliers (IQR method)
| Column | Lower bound | Upper bound | Flagged |
|---|---|---|---|
| `population` | −30.3 M | 51.0 M | 30 |
| `area_km2` | −527 k | 881 k | 35 |

- The **lower bound is negative** in both cases, so IQR can only ever flag big values, never small ones. This is a side effect of the skew.
- The flagged countries are real (India, China, the US, Russia, Canada and so on), not data errors.
- We also compared the z-score method, which flagged only 2 rows because the giants inflate the standard deviation (masking), and IQR on log values, which flagged only tiny places like Pitcairn and South Georgia. We chose plain IQR (decided in this step, applied in cleaning).

## Decisions taken to the cleaning step
| Issue | Decision |
|---|---|
| Empty `borders` | Not missing → label it "No borders" instead of dropping or imputing |
| Missing ISO codes | Keep them empty (inventing a code would be fake data) and add a flag |
| Missing subregion | Fill it from the region (all 5 are in `Antarctic`) |
| Population 0 | Keep it, and flag the row as uninhabited |
| Outliers | IQR, **flag only, do not remove** (see step 5) |

## How to reproduce
```
python src/profiling.py
```
