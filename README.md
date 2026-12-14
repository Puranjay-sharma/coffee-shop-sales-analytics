# Multi-Location Coffee Shop Sales & Menu Performance Analysis

[![Data Pipeline & QA Validation](https://github.com/Puranjay-sharma/coffee-shop-sales-analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/Puranjay-sharma/coffee-shop-sales-analytics/actions/workflows/ci.yml)

**Live Interactive Dashboard:** [Launch Interactive Dashboard (GitHub Pages)](https://puranjay-sharma.github.io/coffee-shop-sales-analytics/) · **Source Dataset:** [Kaggle (`ahmedabbas757/coffee-sales`)](https://www.kaggle.com/datasets/ahmedabbas757/coffee-shop-sales)

An end-to-end **Data Analytics & Business Intelligence** case study transforming **149,116** raw POS line items across three NYC coffee shops into a normalized star-schema data model, verified SQL analytics, zero-trust CI validation checks, executive visualizations, an interactive web dashboard, and a 2-page Power BI (`.pbip`) report.

---

## Executive Snapshot (Jan 1 – Jun 30, 2023)

| Metric | Verified Value |
| :--- | :--- |
| **Total H1 Gross Revenue** | **\$698,812.33** |
| **Total Units Sold** | **214,470** |
| **POS Line Items (Transactions)** | **149,116** (0 nulls, 0 duplicates) |
| **Avg Line Value** | **\$4.69** (`1.44` units/line × `\$3.26` avg revenue/unit) |
| **Jan → Jun Growth** | **+103.8%** monthly revenue (**+110.6%** daily run-rate) |

---

## Key Business Findings

1. **February's headline dip (-6.77%) was a calendar-day illusion:** Because February had 28 days vs. January's 31, **daily revenue actually rose +3.21%** (\$2,634.77/day → \$2,719.47/day), confirming uninterrupted expansion through June (\$5,549.53/day).
2. **Root-Cause Decomposition (`Avg Line Value = Units/Line × Avg Revenue/Unit`):**
   - **Astoria (\$4.59 Avg Line Value):** `1.40` Units/Line × `\$3.27` Rev/Unit → already earns more per unit than Lower Manhattan, but trails on quantity per line.
   - **Lower Manhattan (\$4.81 Avg Line Value):** `1.50` Units/Line × **`\$3.21` Rev/Unit (lowest)** → leads on line value due to multi-item runs, not higher pricing.
   - **Hell's Kitchen (\$4.66 Avg Line Value):** `1.41` Units/Line × **`\$3.30` Rev/Unit (highest)**.
3. **7-Day Demand Holds Steady Across All Neighborhoods:** Testing Weekday (`130d`) vs. Weekend (`51d`) disproves the assumption that Lower Manhattan drops on weekends—daily revenue dips only **-1.12%** (\$1,275.06 vs. \$1,260.76/day), matching Hell's Kitchen (**-0.74%**) and Astoria (**-1.69%**).
4. **Daypart Hourly Intensity & Evening Store Divergence:**
   - **Morning Rush (06:00–10:59, 5 hrs):** \$341,969.53 (**48.94%** | **\$377.87/hr combined**, **~\$125.96/hr per store**)
   - **Midday (11:00–14:59, 4 hrs):** \$168,184.12 (**24.07%** | **\$232.30/hr combined**, **~\$77.43/hr per store**)
   - **Afternoon (15:00–17:59, 3 hrs):** \$122,990.16 (**17.60%** | **\$226.50/hr combined**, **~\$75.50/hr per store**)
   - **Evening (18:00–20:59, 3 active hrs):** \$65,668.52 (**9.40%** | **\$120.94/hr combined**, **~\$40.31/hr per store**)
   - **Hidden Store × Daypart Split:** Evening demand is **residential-only**—**Astoria (\$32,894.95, 14.16%)** and **Hell's Kitchen (\$25,265.94, 10.68%)** generate **88.6%** of chain evening sales, whereas **Lower Manhattan drops to just \$7,507.63 (3.26% of store revenue, ~\$41.48/day)** while drawing **56.95%** of its sales in Morning Rush.

---

## Visual Insights

### Monthly Growth & Store Comparison
![Monthly Revenue Trend](charts/01_monthly_revenue_trend.png)
![Store Performance Comparison](charts/02_store_performance_comparison.png)

### Store Decomposition & Weekday vs. Weekend Check
![Store Decomposition and Weekend Split](charts/06_store_decomposition_and_weekend.png)

### Peak-Hour Staffing Heatmap & Menu Matrix
![Hourly Daypart Heatmap](charts/03_hourly_daypart_heatmap.png)
![Category and Top Products](charts/04_category_and_top_products.png)
![Menu Performance Matrix](charts/05_menu_performance_matrix.png)

---

## Scenario-Based Recommendations *(Illustrative Sensitivity Models)*

> *Note: Revenue figures below are what-if sensitivity scenarios holding observed order volume constant—not guaranteed outcomes.*

1. **Split the Store Upsell Playbook (Illustrative 6-Mo Scenario Range: +\$12.9K to +\$17.8K Gross Revenue):**
   - **Astoria → Quantity Bundles:** Test 2-drink morning combos and pastry add-ons; a scenario lifting Units/Line by `+0.05` at Astoria's \$3.27 unit price represents **+\$8,276.62 / 6 mo** (~\$16.6K/yr), and matching Lower Manhattan's \$4.81 line value represents **+\$11,376.42 / 6 mo**.
   - **Lower Manhattan → Price/Size Upsells:** Test cashier prompts for Large size upgrades and \$0.80 flavor shots; a scenario lifting Rev/Unit from \$3.21 to Astoria's \$3.27 represents **+\$4,643.52 / 6 mo** (~\$9.3K/yr), or **+\$6,470.40 / 6 mo** at Hell's Kitchen's \$3.30.
2. **Maintain 7-Day Store Coverage & Close Lower Manhattan Early at 18:00:** Keep steady weekend staffing across all 3 stores (within 1.7% of weekdays), peak-load 08:00–10:00 AM, keep Astoria & Hell's Kitchen open evenings (`$58.2K` combined demand), and pilot an earlier 18:00 close in Lower Manhattan (`$7.5K` H1 evening total).
3. **Bundle Slow Retail SKUs:** Pair *Loose Tea* (\$1,271–\$1,596/SKU) and *Packaged Chocolate* (\$755/SKU) into morning gift packs.

## How Store Ownership Should Act on These Findings
- **Staff Weekends Like Weekdays:** Allocate full morning (`07:30–10:30`) barista rosters 7 days/week across all three neighborhoods—avoid cutting weekend Lower Manhattan shifts.
- **Run Store-Tailored Cashier Scripts:** Track **Units/Line** weekly in Astoria (bundle focus) and **Avg Rev/Unit** weekly in Lower Manhattan (size/add-on upsell focus) inside the interactive dashboard or What-If Sheet.

---

## How to Reproduce

```bash
pip install -r requirements.txt
python scripts/01_clean_and_star_schema.py
python scripts/02_eda_and_charts.py
python scripts/03_build_interactive_dashboard.py
python scripts/04_verify_sql.py
python scripts/05_validate_pipeline.py
```

## Scope & Limitations
- **Line-item grain:** Each `transaction_id` represents a single POS line item (no grouped `order_id` basket key is present), so ticket metrics are reported strictly as **Avg Line Value**.
- **Gross sales only:** Dataset contains `transaction_qty` and `unit_price`, with no COGS, supplier cost, waste, or labor expense columns; therefore all findings measure **top-line revenue and sales velocity** rather than net profit margin.

## Power BI Project (`powerbi/coffee_shop_dashboard.pbip`)
- **Format:** Source-controlled `.pbip` using **PBIR** report definitions (`40` JSON files) and a clean **TMDL** semantic model.
- **Data Model:** Star schema (`fact_transactions` linked `* : 1` to `dim_date`, `dim_stores`, and `dim_products`) with **Auto Date/Time disabled** (`__PBI_TimeIntelligenceEnabled = 0`) and hidden technical surrogate/raw columns.
- **DAX Measure Library (`_Measures`):** Organized into `Core KPIs`, `Time Intelligence`, and `Daypart Intensity` display folders (including `Total Revenue`, `Avg Line Value`, `MoM Revenue Growth %`, `Morning Rush Share %`, and `Revenue ($K)`).
- **2-Page Report:** **Page 1 (`Executive Overview`)** covers KPI cards, category/month/store slicers, monthly trend, store comparison, category mix, and daypart share; **Page 2 (`Peak Hours & Menu`)** covers the Day-of-Week × Hour matrix, all-80-SKU scatter plot (`Units Sold` vs `Avg Line Value`), and ranked menu performance table.

---

## Project Architecture

```text
01-coffee-shop-sales-analytics/
├── .github/workflows/ci.yml                    # Automated SQL & zero-trust data validation CI
├── requirements.txt                            # Python dependencies
├── docs/
│   ├── data_dictionary.md                      # Star-schema table & column documentation
│   └── index.html                              # GitHub Pages interactive dashboard
├── sql/01_coffee_shop_analysis.sql             # 8 verified CTE & window-function SQL queries
├── scripts/
│   ├── 01_clean_and_star_schema.py             # Audit, cleaning & star-schema CSV builder
│   ├── 02_eda_and_charts.py                    # 6 client-grade 200-DPI Matplotlib/Seaborn charts
│   ├── 03_build_interactive_dashboard.py       # Interactive HTML dashboard generator
│   ├── 04_verify_sql.py                        # SQLite verification runner for SQL queries
│   └── 05_validate_pipeline.py                 # Zero-trust integrity assertions
├── output/                                     # Cleaned CSV + fact_transactions & dim_* tables
├── charts/                                     # 6 high-resolution PNG visualizations
├── powerbi/
│   ├── coffee_shop_dashboard.pbip              # 2-page Power BI Project (PBIR + TMDL)
│   ├── dax_measures.dax                        # DAX measure library
│   └── theme.json                              # Custom executive Power BI JSON theme
└── reports/
    ├── coffee_shop_executive_report.md         # Plain-English executive report
    └── coffee_shop_interactive_dashboard.html  # Standalone interactive browser dashboard
```
