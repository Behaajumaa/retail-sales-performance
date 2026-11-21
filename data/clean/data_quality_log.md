# Data quality log - Retail Store Sales

- Raw rows: **12,575**  
- Clean rows: **11,971** (95.2% retained)  
- Date range: 2022-01-01 to 2025-01-18

| Step | Rows affected | Action |
|---|---:|---|
| Parse dates | 0 | Unparseable dates (none found) |
| Duplicate transaction IDs | 0 | Removed (none found) |
| Missing price_per_unit | 609 | Back-calculated as total_spent / quantity |
| Missing item | 1,213 | Recovered from the unique (category, unit price) -> item map |
| Missing quantity AND total_spent | 604 | Cannot be recovered -> moved to rejected_rows.csv (excluded from revenue KPIs) |
| Missing discount_applied | 3,988 | Labelled 'Unknown' (kept, ~1/3 of rows - too many to drop) |

**Note:** `total_spent` equals price x quantity in every row, including rows flagged with a discount, so the discount flag does not reduce revenue in this dataset.
