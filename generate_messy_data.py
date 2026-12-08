"""Creates a realistic MESSY sales dataset (synthetic, for practice/portfolio use)."""
import numpy as np, pandas as pd
rng = np.random.default_rng(7)
n = 1500
cities = ["Lahore", "Karachi", "Islamabad", "Faisalabad", "Multan"]
cats = {"Electronics": (8000, 90000), "Clothing": (800, 9000), "Home & Kitchen": (1500, 25000), "Books": (300, 3000)}
dates = pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, n), unit="D")
cat = rng.choice(list(cats), n, p=[.25, .35, .25, .15])
price = [rng.integers(*cats[c]) for c in cat]
df = pd.DataFrame({
    "order_id": np.arange(1001, 1001 + n),
    "order_date": dates,
    "customer_name": [f"Customer {i}" for i in rng.integers(1, 400, n)],
    "city": rng.choice(cities, n),
    "category": cat,
    "unit_price": price,
    "quantity": rng.integers(1, 6, n),
})
# --- inject mess ---
df["city"] = [c.lower() if i % 9 == 0 else (c.upper() if i % 13 == 0 else (" " + c + " " if i % 17 == 0 else c)) for i, c in enumerate(df["city"])]
df["order_date"] = [d.strftime("%d/%m/%Y") if i % 4 == 0 else d.strftime("%Y-%m-%d") for i, d in enumerate(df["order_date"])]
df["unit_price"] = [f"Rs. {p:,}" if i % 5 == 0 else str(p) for i, p in enumerate(df["unit_price"])]
df.loc[rng.choice(n, 60, replace=False), "quantity"] = np.nan
df.loc[rng.choice(n, 45, replace=False), "customer_name"] = np.nan
df.loc[rng.choice(n, 25, replace=False), "category"] = df["category"].str.lower()
df.loc[rng.choice(n, 6, replace=False), "quantity"] = 500   # outliers / typos
df = pd.concat([df, df.sample(40, random_state=1)], ignore_index=True)  # duplicates
df = df.sample(frac=1, random_state=3).reset_index(drop=True)
df.to_csv("raw_sales_data.csv", index=False)
print("Created raw_sales_data.csv", df.shape)
