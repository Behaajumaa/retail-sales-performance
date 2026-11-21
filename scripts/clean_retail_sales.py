"""
Project 01 - Retail Sales Performance
Data cleaning pipeline for Kaggle "Retail Store Sales: Dirty for Data Cleaning"
(ahmedmohamed2003/retail-store-sales-dirty-for-data-cleaning)

Run from the project root:
    python scripts/clean_retail_sales.py

Inputs : data/raw/retail_store_sales.csv
Outputs: data/clean/fact_sales.csv            (analysis-ready transactions)
         data/clean/dim_item.csv              (item -> category, unit price)
         data/clean/rejected_rows.csv         (rows that could not be repaired)
         data/clean/data_quality_log.md       (what was wrong and what was done)
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "retail_store_sales.csv"
OUT = ROOT / "data" / "clean"
OUT.mkdir(parents=True, exist_ok=True)

log = []
def note(step, n, action):
    log.append((step, n, action))

# ---------------------------------------------------------------- 1. Load
df = pd.read_csv(RAW)
raw_rows = len(df)
df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

# ---------------------------------------------------------------- 2. Types & text
for c in ["transaction_id", "customer_id", "category", "item", "payment_method", "location"]:
    df[c] = df[c].astype("string").str.strip()
df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce")
note("Parse dates", int(df["transaction_date"].isna().sum()), "Unparseable dates (none found)")

# ---------------------------------------------------------------- 3. Duplicates
dups = df.duplicated(subset="transaction_id").sum()
df = df.drop_duplicates(subset="transaction_id")
note("Duplicate transaction IDs", int(dups), "Removed (none found)")

# ---------------------------------------------------------------- 4. Price per unit
# Rule: total_spent = price_per_unit * quantity (verified: 0 mismatches in complete rows)
m = df["price_per_unit"].isna() & df["total_spent"].notna() & df["quantity"].notna()
df.loc[m, "price_per_unit"] = (df.loc[m, "total_spent"] / df.loc[m, "quantity"]).round(2)
note("Missing price_per_unit", int(m.sum()), "Back-calculated as total_spent / quantity")

# ---------------------------------------------------------------- 5. Item
# Each (category, price) pair maps to exactly one item (verified: 200 pairs, 0 ambiguous)
lookup = (df.dropna(subset=["item", "price_per_unit"])
            .drop_duplicates(["category", "price_per_unit"])
            .set_index(["category", "price_per_unit"])["item"])
m = df["item"].isna()
keys = list(zip(df.loc[m, "category"], df.loc[m, "price_per_unit"]))
df.loc[m, "item"] = [lookup.get(k, pd.NA) for k in keys]
note("Missing item", int(m.sum()), "Recovered from the unique (category, unit price) -> item map")

# ---------------------------------------------------------------- 6. Quantity / total
# Quantity and total are missing together, so neither can be derived -> quarantine
bad = df["quantity"].isna() | df["total_spent"].isna()
df.loc[bad].to_csv(OUT / "rejected_rows.csv", index=False)
df = df.loc[~bad].copy()
note("Missing quantity AND total_spent", int(bad.sum()),
     "Cannot be recovered -> moved to rejected_rows.csv (excluded from revenue KPIs)")

# ---------------------------------------------------------------- 7. Discount flag
na = df["discount_applied"].isna().sum()
df["discount_applied"] = (df["discount_applied"].map({True: "Yes", False: "No", "True": "Yes", "False": "No"})
                                                .fillna("Unknown"))
note("Missing discount_applied", int(na), "Labelled 'Unknown' (kept, ~1/3 of rows - too many to drop)")

# ---------------------------------------------------------------- 8. Final types & derived columns
df["quantity"] = df["quantity"].astype(int)
df["customer_id"] = df["customer_id"].str.replace("CUST_", "C", regex=False)
df["item_code"] = df["item"]
df["item_no"] = df["item"].str.extract(r"Item_(\d+)_")[0].astype(int)
df["item"] = df["category"].str.split().str[0] + " #" + df["item_no"].astype(str).str.zfill(2)
df["year"] = df["transaction_date"].dt.year
df["month"] = df["transaction_date"].dt.to_period("M").dt.to_timestamp()
df["weekday"] = df["transaction_date"].dt.day_name()
df["basket_size"] = pd.cut(df["quantity"], [0, 3, 7, 10], labels=["Small (1-3)", "Medium (4-7)", "Large (8-10)"])
df["price_band"] = pd.cut(df["price_per_unit"], [0, 15, 30, 50], labels=["Budget (<15)", "Mid (15-30)", "Premium (30+)"])

# Category groups for a cleaner top-level view
group = {"Food": "Grocery", "Milk Products": "Grocery", "Butchers": "Grocery",
         "Beverages": "Grocery", "Patisserie": "Grocery",
         "Electric household essentials": "Home & Tech",
         "Computers and electric accessories": "Home & Tech", "Furniture": "Home & Tech"}
df["department"] = df["category"].map(group)

# Partial-period flag: data ends 2025-01-18, so Jan-2025 is incomplete
last = df["transaction_date"].max()
df["is_complete_month"] = df["month"] < last.to_period("M").to_timestamp()

# ---------------------------------------------------------------- 9. Validate
assert df["transaction_id"].is_unique
assert df[["item", "price_per_unit", "quantity", "total_spent"]].notna().all().all()
assert ((df["price_per_unit"] * df["quantity"] - df["total_spent"]).abs() < 0.01).all()
assert df["item"].nunique() == 200

# ---------------------------------------------------------------- 10. Save
cols = ["transaction_id", "transaction_date", "month", "year", "weekday", "customer_id",
        "department", "category", "item", "item_code", "price_per_unit", "price_band",
        "quantity", "basket_size", "total_spent", "payment_method", "location",
        "discount_applied", "is_complete_month"]
df[cols].sort_values("transaction_date").to_csv(OUT / "fact_sales.csv", index=False)
(df[["item", "item_code", "department", "category", "price_per_unit"]]
   .drop_duplicates().sort_values(["category", "item"])
   .to_csv(OUT / "dim_item.csv", index=False))

with open(OUT / "data_quality_log.md", "w", encoding="utf-8") as f:
    f.write("# Data quality log - Retail Store Sales\n\n")
    f.write(f"- Raw rows: **{raw_rows:,}**  \n- Clean rows: **{len(df):,}** "
            f"({len(df)/raw_rows:.1%} retained)  \n- Date range: {df.transaction_date.min():%Y-%m-%d} "
            f"to {last:%Y-%m-%d}\n\n")
    f.write("| Step | Rows affected | Action |\n|---|---:|---|\n")
    for s, n, a in log:
        f.write(f"| {s} | {n:,} | {a} |\n")
    f.write("\n**Note:** `total_spent` equals price x quantity in every row, including rows "
            "flagged with a discount, so the discount flag does not reduce revenue in this dataset.\n")

print(f"raw={raw_rows} clean={len(df)} rejected={int(bad.sum())}")
for s, n, a in log:
    print(f"{s:35} {n:>6}  {a}")
