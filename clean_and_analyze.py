"""
Project: Sales Data Cleaning & Analysis (Pandas)
Goal: Turn a messy sales export into a clean dataset and answer business questions.
Dataset: synthetic messy data created by generate_messy_data.py (practice data, not real customers).
"""
import re
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")
raw = pd.read_csv("raw_sales_data.csv")
df = raw.copy()
log = []

# ---------- CLEANING ----------
log.append(f"Raw rows: {len(df)}")

n = df.duplicated().sum(); df = df.drop_duplicates()
log.append(f"Removed {n} exact duplicate rows")

df["city"] = df["city"].str.strip().str.title()
df["category"] = df["category"].str.strip().str.title()
log.append("Standardized city and category text (trim spaces, consistent casing)")

df["unit_price"] = df["unit_price"].astype(str).apply(lambda s: re.sub(r"[^\d.]", "", s)).astype(float)
log.append("Converted unit_price from text like 'Rs. 12,500' to numbers")

d1 = pd.to_datetime(df["order_date"], format="%Y-%m-%d", errors="coerce")
d2 = pd.to_datetime(df["order_date"], format="%d/%m/%Y", errors="coerce")
df["order_date"] = d1.fillna(d2)
log.append(f"Parsed two mixed date formats; unparseable dates: {int(df['order_date'].isna().sum())}")

missing_q = int(df["quantity"].isna().sum())
df["quantity"] = df["quantity"].fillna(df["quantity"].median())
log.append(f"Filled {missing_q} missing quantities with the median ({df['quantity'].median():.0f})")

missing_c = int(df["customer_name"].isna().sum())
df["customer_name"] = df["customer_name"].fillna("Unknown")
log.append(f"Filled {missing_c} missing customer names with 'Unknown'")

out = (df["quantity"] > 50).sum()
df = df[df["quantity"] <= 50]
log.append(f"Removed {out} rows with impossible quantities (>50 items per order)")

df["quantity"] = df["quantity"].astype(int)
df["revenue"] = df["unit_price"] * df["quantity"]
df["month"] = df["order_date"].dt.to_period("M").astype(str)
log.append(f"Clean rows: {len(df)}")
df.to_csv("clean_sales_data.csv", index=False)

print("\n".join(log))
with open("cleaning_log.txt", "w") as f:
    f.write("\n".join(log))

# ---------- ANALYSIS ----------
total = df["revenue"].sum()
print(f"\nTotal revenue: Rs. {total:,.0f} | Orders: {len(df)} | Avg order value: Rs. {df['revenue'].mean():,.0f}")

monthly = df.groupby("month")["revenue"].sum()
by_cat = df.groupby("category")["revenue"].sum().sort_values(ascending=False)
by_city = df.groupby("city")["revenue"].sum().sort_values(ascending=False)
top_cust = df[df["customer_name"] != "Unknown"].groupby("customer_name")["revenue"].sum().nlargest(5)

print("\nRevenue by category:\n", by_cat.round(0).to_string())
print("\nRevenue by city:\n", by_city.round(0).to_string())
print("\nBest month:", monthly.idxmax(), f"(Rs. {monthly.max():,.0f})", "| Weakest month:", monthly.idxmin())
print("\nTop 5 customers:\n", top_cust.round(0).to_string())

fig, ax = plt.subplots(figsize=(10, 4.5))
monthly.plot(marker="o", ax=ax, color="teal")
ax.set_title("Monthly Revenue (2025)"); ax.set_ylabel("Revenue (Rs.)"); ax.set_xlabel("")
plt.xticks(rotation=45); plt.tight_layout(); plt.savefig("01_monthly_revenue.png", dpi=150); plt.close()

fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
sns.barplot(x=by_cat.values, y=by_cat.index, hue=by_cat.index, palette="viridis", legend=False, ax=ax[0])
ax[0].set_title("Revenue by Category"); ax[0].set_xlabel("Revenue (Rs.)"); ax[0].set_ylabel("")
sns.barplot(x=by_city.values, y=by_city.index, hue=by_city.index, palette="mako", legend=False, ax=ax[1])
ax[1].set_title("Revenue by City"); ax[1].set_xlabel("Revenue (Rs.)"); ax[1].set_ylabel("")
plt.tight_layout(); plt.savefig("02_category_city_revenue.png", dpi=150); plt.close()

pivot = df.pivot_table(index="city", columns="category", values="revenue", aggfunc="sum")
plt.figure(figsize=(9, 4.5))
sns.heatmap(pivot / 1e6, annot=True, fmt=".1f", cmap="YlGnBu")
plt.title("Revenue Heatmap: City x Category (Rs. millions)")
plt.tight_layout(); plt.savefig("03_city_category_heatmap.png", dpi=150); plt.close()

# Excel summary report
with pd.ExcelWriter("sales_summary_report.xlsx") as xw:
    monthly.reset_index().to_excel(xw, sheet_name="Monthly", index=False)
    by_cat.reset_index().to_excel(xw, sheet_name="By Category", index=False)
    by_city.reset_index().to_excel(xw, sheet_name="By City", index=False)
    top_cust.reset_index().to_excel(xw, sheet_name="Top Customers", index=False)
