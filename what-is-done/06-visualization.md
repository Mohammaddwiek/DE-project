# Step 6 - Visualization

**Date:** 2026-12-03
**Script:** `src/visualize.py` (pandas + matplotlib + seaborn)
**Input:** `data/clean/countries_clean.csv`
**Output:** 5 charts in `figures/`

## Style choices
| Choice | Reason |
|---|---|
| seaborn `darkgrid` theme, 150 dpi PNG | Readable in the report and on a slide |
| **One fixed colour per region** (`PALETTE`) | Africa is always the same colour in every chart, so the charts can be compared |
| **Log scales** for population and area | Both are heavily right-skewed (skew 9.5 and 5.9, see step 4). On a linear axis almost every country would be squashed into one bar or one corner. |
| A small `save()` helper | Same layout, resolution and folder for every chart |

---

## 1. Population distribution
![Population histogram](../figures/01_population_histogram.png)

**Type:** histogram with a KDE curve, log x-axis, dashed line at the median.
**Note:** the 2 uninhabited islands (population 0) are left out, because log(0) does not exist.

**What it shows:** on a log scale, population looks roughly bell-shaped around the median of about **5 million**. Most countries have between 100 thousand and 100 million people. There is a long tail of tiny territories (Pitcairn Islands 35, South Georgia 32) and only two countries above 1 billion (India, China).

---

## 2. Countries per region
![Region bar chart](../figures/02_region_bar_chart.png)

**Type:** bar chart, sorted from most to fewest, with counts on the bars.

**What it shows:** Africa has the most entries (60), then the Americas (56), Europe (54) and Asia (52). Oceania has 27 and the Antarctic 5. Most Oceania and Antarctic entries are small islands and territories, not sovereign states.

---

## 3. Most densely populated places
![Top density bar chart](../figures/03_top_density_bar_chart.png)

**Type:** horizontal bar chart of the top 10 by `density_per_km2`, coloured by region.

**What it shows:** the densest places are all **small city-states and territories**: Macau (≈ 22,900 people/km²), Monaco (≈ 19,200), Singapore, Hong Kong and Gibraltar. Big countries never come close. High density goes with a small area, not with a large population.

---

## 4. Area vs population
![Area vs population scatter](../figures/04_area_population_scatter.png)

**Type:** scatter plot, log-log axes, coloured by region. The 2 uninhabited islands are left out (log of 0).

**What it shows:** there is a clear **positive relationship**: bigger countries tend to have more people (the correlation of the log values is about 0.81). The points that fall far below the trend are big but almost empty places: **Antarctica** (14 M km², 1,300 people), Greenland, Svalbard and Jan Mayen, the Falkland Islands and the southern Antarctic islands.

---

## 5. Language diversity by region
![Language diversity bar chart](../figures/05_language_diversity_bar_chart.png)

**Type:** bar chart of the number of **distinct** official languages per region.
**How:** the `languages` text is split on `"; "` and exploded into one row per language **only inside this chart**, then counted with `nunique()` per region. The clean table itself keeps one row per country (option A from step 3).

**What it shows:** Europe has the most distinct official languages (51), then Africa (47) and Asia (43). The Americas have only 13, even though they have 56 countries and territories, because most of them use English, Spanish, Portuguese or French.

---

## How to reproduce
```
python src/visualize.py
```
