# Executive Sales & Menu Performance Report — Multi-Location Coffee Shop

**Prepared for:** Coffee Shop Operations & Ownership (3 Locations: Hell's Kitchen, Astoria, Lower Manhattan)  
**Source Dataset:** [Kaggle — Coffee Shop Sales (`ahmedabbas757/coffee-sales`)](https://www.kaggle.com/datasets/ahmedabbas757/coffee-sales)  
**Period Covered:** January 1, 2023 – June 30, 2023 (181 days: 130 weekdays, 51 weekend days)  
**Records Audited:** 149,116 POS line items (214,470 total units sold, 0 missing values, 0 duplicate rows)  
**Scope Note:** Dataset reflects gross line-item POS sales (`transaction_qty × unit_price`). No COGS, labor cost, or multi-item basket `order_id` fields are present.

---

## Executive Summary

1. **Monthly revenue more than doubled (+103.8%) over six months**—and daily run-rate grew **+110.6%**—climbing from **\$81,677.74 in January (\$2,634.77/day)** to **\$166,485.88 in June (\$5,549.53/day)**, reaching **\$698,812.33 total H1 revenue** at an **Avg Line Value of \$4.69**.
2. **February's headline dip (-6.77%) was a calendar-day illusion:** Because February had 28 days vs. January's 31, **daily revenue actually increased +3.21%** (from \$2,634.77/day to \$2,719.47/day), confirming uninterrupted growth across all six months.
3. **Morning Rush (06:00–10:59 AM) drives 48.94% of revenue (\$377.87/hr daily avg, 3-store combined; ~\$125.96/hr per store)**—while Store × Daypart cross-tabbing exposes a stark evening split: **Astoria (\$32,894.95, 14.16%)** and **Hell's Kitchen (\$25,265.94, 10.68%)** produce **88.6%** of chain Evening (18:00–20:59) revenue, whereas **Lower Manhattan drops to \$7,507.63 (3.26% of store revenue, ~\$41.48/day)** after pulling **56.95%** of its revenue in Morning Rush.
4. **Root-Cause Store Decomposition (`Avg Line Value = Units/Line × Avg Revenue/Unit`):** Lower Manhattan leads in **Avg Line Value (\$4.81)** strictly on higher **Units/Line (1.50)**—its **Avg Revenue/Unit (\$3.21)** is actually the *lowest* of all three stores. Meanwhile, Astoria (**\$4.59 Avg Line Value**) already earns more per unit (**\$3.27**) but trails on **Units/Line (1.40)**.
5. **7-Day Demand Holds Steady Across Neighborhoods:** Lower Manhattan does **not** dip on weekends (**\$1,275.06/day** weekday vs. **\$1,260.76/day** weekend, **-1.12%**), matching Astoria (**-1.69%**) and Hell's Kitchen (**-0.74%**).

---

## 1. Monthly Growth & Daily Run-Rate

| Month | Days | Revenue | Daily Run-Rate | Units Sold | Transactions | MoM Revenue % | MoM Daily % |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Jan 2023 | 31 | \$81,677.74 | \$2,634.77 | 24,870 | 17,314 | — | — |
| Feb 2023 | 28 | \$76,145.19 | \$2,719.47 | 23,550 | 16,359 | -6.77% | +3.21% |
| Mar 2023 | 31 | \$98,834.68 | \$3,188.22 | 30,406 | 21,229 | +29.80% | +17.24% |
| Apr 2023 | 30 | \$118,941.08 | \$3,964.70 | 36,469 | 25,335 | +20.34% | +24.35% |
| May 2023 | 31 | \$156,727.76 | \$5,055.73 | 48,233 | 33,527 | +31.77% | +27.52% |
| Jun 2023 | 30 | \$166,485.88 | \$5,549.53 | 50,942 | 35,352 | +6.23% | +9.77% |

---

## 2. Store Performance, Metric Decomposition & Weekend Check

| Store Location | Revenue | Share % | Transactions | Units Sold | Avg Line Value | Units / Line | Avg Rev / Unit |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hell's Kitchen | \$236,511.17 | 33.84% | 50,735 | 71,737 | \$4.66 | 1.41 | \$3.30 |
| Astoria | \$232,243.91 | 33.23% | 50,599 | 70,991 | \$4.59 | 1.40 | \$3.27 |
| Lower Manhattan | \$230,057.25 | 32.92% | 47,782 | 71,742 | \$4.81 | 1.50 | \$3.21 |

### Weekday vs. Weekend Daily Run-Rate by Store (130 Weekdays vs. 51 Weekend Days)

| Store Location | Weekday Daily Rev | Weekend Daily Rev | Weekend vs. Weekday % |
| :--- | ---: | ---: | ---: |
| Hell's Kitchen | \$1,309.43 | \$1,299.70 | -0.74% |
| Astoria | \$1,289.25 | \$1,267.47 | -1.69% |
| Lower Manhattan | \$1,275.06 | \$1,260.76 | -1.12% |

---

## 3. Daypart & Hourly Intensity Insights (3-Store Combined vs. Per Store)

| Daypart | Active Hours | Revenue | 6-Mo Rev / Clock Hr | Avg Daily \$/Hr (3-Store) | Avg Daily \$/Hr (Per Store) | Share % | Transactions | Units Sold |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Morning Rush (06-10) | 5 | \$341,969.53 | \$68,393.91 | \$377.87 | \$125.96 | 48.94% | 71,985 | 103,594 |
| Midday (11-14) | 4 | \$168,184.12 | \$42,046.03 | \$232.30 | \$77.43 | 24.07% | 36,121 | 52,071 |
| Afternoon (15-17) | 3 | \$122,990.16 | \$40,996.72 | \$226.50 | \$75.50 | 17.60% | 26,817 | 38,504 |
| Evening (18-20) | 3 | \$65,668.52 | \$21,889.51 | \$120.94 | \$40.31 | 9.40% | 14,193 | 20,301 |

---

## 4. Category Mix & Menu Winners

| Product Category | Revenue | Share % | Units Sold | Transactions | Weighted Avg Unit Price |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Coffee | \$269,952.45 | 38.63% | 89,250 | 58,416 | \$3.02 |
| Tea | \$196,405.95 | 28.11% | 69,737 | 45,449 | \$2.82 |
| Bakery | \$82,315.64 | 11.78% | 23,214 | 22,796 | \$3.55 |
| Drinking Chocolate | \$72,416.00 | 10.36% | 17,457 | 11,468 | \$4.15 |
| Coffee beans | \$40,085.25 | 5.74% | 1,828 | 1,753 | \$21.93 |
| Branded | \$13,607.00 | 1.95% | 776 | 747 | \$17.53 |
| Loose Tea | \$11,213.60 | 1.60% | 1,210 | 1,210 | \$9.27 |
| Flavours | \$8,408.80 | 1.20% | 10,511 | 6,790 | \$0.80 |
| Packaged Chocolate | \$4,407.64 | 0.63% | 487 | 487 | \$9.05 |

- **Top-heavy beverage concentration:** Coffee, Tea, Bakery, and Drinking Chocolate produce **88.88%** of all revenue, while retail merchandise and packaged goods (*Coffee beans, Branded, Loose Tea, Packaged Chocolate*) combine for **9.92%**.
- **Large specialty drinks lead SKU earnings:** *Sustainably Grown Organic Lg* (**\$21,151.75**), *Dark chocolate Lg* (**\$21,006.00**), *Latte Rg* (**\$19,112.25**), *Cappuccino Lg* (**\$17,641.75**), and *Morning Sunrise Chai Lg* (**\$17,384.00**) are the top 5 single revenue items.

---

## 5. Scenario-Based Revenue Opportunities *(Illustrative, Not Guarantees)*

> *Methodology Note: Uplift figures below are static sensitivity scenarios holding observed transaction volume constant. Actual results depend on menu mix elasticity, promo cost, and guest adoption.*

1. **Split the Store Upsell Playbook (Illustrative 6-Mo Scenario Range: +\$12,920 to +\$17,847 Gross Revenue):**
   - **Astoria (Target Quantity / Line):** Astoria already earns **\$3.27/unit** (higher than Lower Manhattan's \$3.21) but trails on **Units/Line (1.40 vs. 1.50)**. Under a *bundle scenario*, introducing 2-drink morning combos and coffee+pastry bundles to lift Units/Line by **+0.05** corresponds to **+\$8,276.62** over 6 months (**~\$16.6K/year**), while matching Lower Manhattan's \$4.81 Avg Line Value corresponds to **+\$11,376.42** (**~\$22.8K/year**).
   - **Lower Manhattan (Target Unit Price):** Lower Manhattan already sells **1.50 Units/Line** (group/office runs) but has the lowest realized unit price (**\$3.21**). Under an *upsell scenario*, prompting **Large size upgrades** and **\$0.80 flavor shots** to match Astoria's \$3.27 unit price corresponds to **+\$4,643.52** in 6 months (**~\$9.3K/year**), or **+\$6,470.40** at Hell's Kitchen's \$3.30 (**~\$12.9K/year**).
2. **Keep Steady 7-Day Store Staffing & Pilot an 18:00 Close in Lower Manhattan Only:** Do **not** cut Lower Manhattan weekend shifts (weekend daily revenue is within **1.12%** of weekdays). Instead, concentrate peak barista staffing during **06:00–10:59 (\$125.96/hr per store)**, keep Astoria (\$32.9K) & Hell's Kitchen (\$25.3K) open evenings with bakery bundles, and pilot an earlier 18:00 close in Lower Manhattan (\$7,507.63 total H1 evening sales).
3. **Bundle Slow Retail SKUs:** Packaged Chocolate (\$755.20 for *Dark chocolate* over 6 months) and Loose Tea (\$1,270.90–\$1,596.00/SKU) move slowly on their own—pair them into morning gift combos or counter displays.

---

## 6. How Store Ownership Should Act Weekly (Operator Playbook)

- **Daily Shift Roster (`07:30–10:30` Peak Prep):** Schedule peak baristas across every day of the week—including Saturdays and Sundays in Lower Manhattan—since daily demand stays within 1.7% across weekdays and weekends.
- **Location-Specific Register Prompts:** Brief **Astoria** cashiers on *"Add a pastry or second cup"* multi-unit bundles, while coaching **Lower Manhattan** baristas on *"Make it a Large or add an \$0.80 syrup"* prompts.
- **Monday Morning KPI Check:** Track store-level **Units/Line** alongside **Avg Revenue/Unit** weekly inside the dashboard rather than chasing generic Avg Line Value alone.
