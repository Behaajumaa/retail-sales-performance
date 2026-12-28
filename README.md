<img src="brand/header.webp" width="100%" alt="Retail sales performance: large baskets bring in half the revenue. 49% of revenue comes from large baskets, 30% of all orders.">

# Project 01 — Retail Sales Performance

![Dashboard design v2](design/p01v2_mockup.png)

**Business question:** What drives revenue for a mixed grocery / home & tech retailer, and where should the business focus?

**Dataset:** [Retail Store Sales: Dirty for Data Cleaning](https://www.kaggle.com/datasets/ahmedmohamed2003/retail-store-sales-dirty-for-data-cleaning) (Kaggle). 12,575 transactions, 25 customers, 8 categories, 200 items, Jan 2022 – Jan 2025.

**Tools:** Python (pandas) for cleaning · Figma for dashboard design · Power BI (PBIP, Power Query, DAX) for the report.

**Palette — "Forest Market"** (from Color Hunt): `#15370D` · `#728E6D` · `#E5CD82` · `#FFF2B4`

## 1. Data cleaning (`scripts/clean_retail_sales.py`)

| Issue found | Rows | Fix |
|---|---:|---|
| Missing `Price Per Unit` | 609 | Back-calculated as Total ÷ Quantity (the rule holds in 100% of complete rows) |
| Missing `Item` | 1,213 | Recovered: every (Category, Price) pair maps to exactly one item |
| Missing `Quantity` **and** `Total Spent` | 604 | Not recoverable, so moved to `rejected_rows.csv` |
| Missing `Discount Applied` | 3,988 | Labelled "Unknown" (too many rows to drop) |
| Duplicates / bad dates | 0 | Checked |

Result: **11,971 clean rows (95.2% retained)**. Assertions confirm unique IDs, no nulls, Price × Qty = Total, and 200 items. Derived columns: month, year, weekday, department, basket size, price band, and a complete-month flag (Jan 2025 is partial).

## 2. Key insights

- **$1.55M revenue**, 11,971 transactions, **$129.65 average order**, 66,276 units.
- **Large baskets (8–10 units)** are 30% of orders but **49% of revenue**.
- **Premium items (30+)** are 32% of orders but **49% of revenue**.
- 2024 revenue **+6.8% vs 2023**, after a 3.7% dip from 2022.
- Channel, payment method and discount flag move average order value by less than ±1.5%. **Discounts are not lifting basket value.**
- Categories are tightly balanced: Butchers leads with $208K and Milk Products trails with $180K.

**Recommendation:** focus promotions on growing basket size (bundles, multi-buy) and premium items rather than on blanket discounts.

## 3. Dashboard design (v2)

The v2 redesign applies techniques from the **How to Power BI** YouTube channel:

| Principle | How it's applied |
|---|---|
| Pixel-perfect grid | 72px sidebar, 24px margins, 16px gutters; every visual's x/y/width/height is calculated (`build_svg_v2.py` and `build_pbip_v2.py` share the grid) |
| White space and grouping | Visuals sit 8px inside rounded placeholders; the 4 KPIs share one panel instead of 4 boxes |
| Rounded corners and soft shadows, no borders | 14px radius, shadow at 7% opacity |
| Design outside Power BI | Background (cards, sidebar, icons, labels) built in Figma and loaded as one image, so fewer objects and faster load |
| Remove clutter | No axis titles, data labels instead of value axes, area chart y-axis starts at 0 |
| Button slicers for few options | Channel and Year as horizontal tile slicers |
| Color with meaning plus gradients | Forest = revenue focus; bars use a value-based sage-to-forest gradient; theme JSON keeps it consistent |
| Insight, not just looks | Every chart title is a DAX measure that states the finding and updates with filters, e.g. "Large baskets: 30% of orders → 49% of revenue" |

## 4. Power BI build

- `design/`: Figma mockup and Power BI background (also in the JUSSOR DASHBOARD Figma file).
- `powerbi/Retail Sales Performance.pbip`: open in Power BI Desktop and click **Refresh**.
  - Model: `Sales` fact plus `Date` table, 21 DAX measures (core KPIs, YoY deltas vs last full year, dynamic insight titles)
  - Page: KPI panel with YoY deltas, monthly area trend, category bars, basket-size donut, price-band columns, channel × payment, and 2 button slicers. v1 is kept in `powerbi/_v1_archive`.

## Folder

```
data/raw      original Kaggle zip + csv
data/clean    fact_sales.csv, dim_item.csv, rejected_rows.csv, data_quality_log.md
scripts       clean_retail_sales.py, build_dashboard_svg.py, build_pbip.py
design        mockup + background (PNG/SVG)
powerbi       PBIP project
```

---

<a href="https://behaajumaa.github.io/"><picture><source media="(prefers-color-scheme: dark)" srcset="brand/mark-dark.svg"><img src="brand/mark-light.svg" width="28" alt="Behaa Jumaa logo"></picture></a>

**Behaa Jumaa**, data analyst. [Portfolio](https://behaajumaa.github.io/) · [LinkedIn](https://www.linkedin.com/in/behaa-jumaa/) · [More projects](https://github.com/Behaajumaa)
