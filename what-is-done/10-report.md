# Step 10 - Final report

**Date:** 2026-12-30
**Files:** `src/report_figures.py` → `report/figures/`, `report/final_report.html` → `report/final_report.pdf` (10 pages)

## Contents
1. Data and pipeline
2. Engineered features (table)
3. Analytical findings with statistics: population skew, area as the strongest predictor (r = 0.81), region and border differences, region shares
4. Baseline model: setup, test results, stability over 50 splits, coefficients, biggest misses, limitations
5. Interactive dashboard with screenshots
6. Data ethics paragraph
7. AI use
8. How to reproduce

## How the PDF is made
```
python src/report_figures.py
```
Then print `report/final_report.html` to PDF from the browser (Ctrl+P → Save as PDF, without headers and footers). Every number in the report was checked against the script output.
