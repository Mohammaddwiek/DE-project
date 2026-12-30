# Step 8 - Baseline model

**Date:** 2026-12-30
**Script:** `src/model.py` (pandas + numpy + scikit-learn)
**Input:** `data/features/countries_features.csv`
**Output:** `data/model/predictions.csv`, `data/model/model.joblib`

## The question
How well can geography predict how many people live in a country?

## Setup
| Part | Choice |
|---|---|
| Model | Linear regression (scikit-learn `LinearRegression`) |
| Target | `log10(population)`. Predictions are turned back into people with `10 ** prediction`. |
| Inputs | `log_area`, `distance_from_equator`, `is_multilingual`, `border_count`, and `region` as one-hot columns (`pd.get_dummies`) |
| Rows | 252: the 2 uninhabited islands are left out, because log10(0) does not exist |
| Split | `train_test_split`: 80% train (201 rows), 20% test (51 rows), `random_state=1` |
| Saved | Predictions for all 252 rows with a `split` column (train/test), and the model itself for the dashboard |

### Why log10
Population is extremely skewed: from 35 people (Pitcairn) to 1.4 billion (India). A model on raw numbers would chase China and India and could predict negative populations. On a log scale each step of 1 means 10× more people, so small and large countries count the same.

### Why `density_per_km2` is not an input
Density is population ÷ area. With density and area as inputs, the model could work out the population exactly. That would be **data leakage**, using the answer to predict the answer.

## Result (test set, 51 countries the model never saw)
| Measure | Value | Meaning |
|---|---|---|
| R² | **0.890** | The inputs explain 89% of the differences in log population |
| MAE (log10) | **0.394** | A typical miss is a factor of 10^0.394 ≈ **2.5** |
| Baseline MAE | 1.281 | Always guessing the training average misses by a factor of about **19** |

### How often is it close?
| Prediction within… | Share of test countries |
|---|---|
| 2× of the real population | 47% |
| 3× | 71% |
| 5× | 82% |
| 10× | 96% |

**Population size group:** 74.5% of test countries are placed in the correct group (Small / Medium / Large / Very Large), and none is more than one group off.

### How stable is this?
One 80/20 split depends on which countries end up in the test set. Repeating the split with 50 different `random_state` values gave a mean **R² of 0.84** (range 0.69–0.90). Our split (0.89) is on the lucky side, so **0.84 is the fairer number to quote**. Area alone already gives R² 0.78 on our test set, so area is by far the most important input.

## Coefficients
The model predicts log10(population), so a coefficient of 0.3 means about 2× more people.

| Input | Coefficient | Meaning |
|---|---|---|
| `log_area` | 0.675 | 10× more area → about 10^0.675 ≈ **4.7× more people** |
| `border_count` | 0.036 | Each extra neighbour → about 9% more people |
| `is_multilingual` | 0.151 | About 1.4× more people, all else equal |
| `distance_from_equator` | −0.024 | Each 10° from the equator → about 42% fewer people |
| Region | Europe 1.244, Asia 1.121, Africa 0.357, Americas 0.319, Oceania −0.269, Antarctic −2.772 | Only the **differences** between regions mean something, e.g. Asia vs Oceania: 1.39 → about 25× more people for the same area |

**Note for the defense:** `get_dummies` keeps a column for every region, and the model also has an intercept. The region columns always add up to 1, so a single region number has no meaning on its own (the "dummy variable trap"). The predictions are not affected. Only the differences between regions can be interpreted.

## Biggest misses (test set)
| Fewer predicted than real | Real | Predicted | | More predicted than real | Real | Predicted |
|---|---|---|---|---|---|---|
| Bangladesh | 169.8 M | 18.9 M | | Laos | 7.7 M | 45.9 M |
| Japan | 122.7 M | 15.8 M | | South Ossetia | 56,520 | 847,000 |
| Haiti | 11.9 M | 1.6 M | | US Minor Outlying Islands | 300 | 11,480 |
| Dominican Republic | 11.5 M | 1.7 M | | Abkhazia | 244,236 | 1.4 M |

The model only sees size and location. It cannot see that Bangladesh lies on one of the world's most fertile river deltas, that Japan is densely settled, or that remote islands have only a research station.

## Limitations
- One 80/20 split, so the score moves with the split (see stability above).
- A typical miss is a factor of 2.5, so this is a **baseline**, not an exact estimate.
- Region is a political grouping and is a model input (see the ethics paragraph in the report).
- The population values are a snapshot from the REST Countries API (November 2026) and are not all from the same year.

## How to reproduce
```
python src/model.py
```
Running it twice gives identical files (checked with md5).
