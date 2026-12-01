import json
import numpy as np
import pandas as pd
from faker import Faker

rng = np.random.default_rng(42)
fake = Faker()
Faker.seed(42)

START, END = pd.Timestamp("2024-01-01"), pd.Timestamp("2026-10-31")
N = 5000  # customers

# --- Regions and agents ---
regions = pd.DataFrame({
    "region_id": range(1, 9),
    "region_name": ["Nairobi", "Kisumu", "Mombasa", "Nakuru",
                    "Eldoret", "Kakamega", "Meru", "Kisii"],
})
agents = pd.DataFrame({
    "agent_id": range(1, 61),
    "agent_name": [fake.name() for _ in range(60)],
    "region_id": rng.integers(1, 9, 60),
    "hire_date": START + pd.to_timedelta(rng.integers(-400, 0, 60), unit="D"),
})

# --- Customers ---
customers = pd.DataFrame({
    "customer_id": range(1, N + 1),
    "customer_name": [fake.name() for _ in range(N)],
    "phone": ["07" + str(x).zfill(8) for x in rng.integers(0, 10**8, N)],
    "agent_id": rng.integers(1, 61, N),
    "signup_date": START + pd.to_timedelta(
        rng.integers(0, (END - START).days - 60, N), unit="D"),
})
customers = customers.merge(agents[["agent_id", "region_id"]], on="agent_id", how="left")
customers = customers.merge(regions, on="region_id", how="left").rename(
    columns={"region_name": "region"}).drop(columns="region_id")

# --- Devices (one per customer) ---
products = pd.DataFrame({
    "product": ["Basic Lamp", "Home 60", "Home 400", "TV Bundle"],
    "cash_price": [3000, 9500, 24000, 38000],
    "daily_rate": [30, 60, 120, 180],
    "term_days": [180, 365, 365, 540],
})
picked = products.sample(N, replace=True, weights=[.4, .3, .2, .1],
                         random_state=1).reset_index(drop=True)
devices = pd.concat([customers[["customer_id", "signup_date"]], picked], axis=1)
devices["device_id"] = range(1001, 1001 + N)
devices["activation_date"] = devices["signup_date"] + pd.Timedelta(days=2)
devices = devices.drop(columns="signup_date")

# --- Payments (~100k rows) ---
rows = []
for d in devices.itertuples():
    max_days = min((END - d.activation_date).days, d.term_days)
    if max_days <= 0:
        continue
    n = int(rng.integers(5, 40))
    for day in np.sort(rng.integers(1, max_days + 1, n)):
        rows.append((
            d.device_id,
            d.activation_date + pd.Timedelta(days=int(day)),
            float(d.daily_rate * rng.integers(1, 8)),
            rng.choice(["M-Pesa", "Cash", "Bank"], p=[.85, .10, .05]),
        ))
payments = pd.DataFrame(rows, columns=["device_id", "payment_date", "amount", "channel"])
payments.insert(0, "payment_id", range(1, len(payments) + 1))
payments["loaded_at"] = payments["payment_date"] + pd.to_timedelta(
    rng.choice([0, 0, 0, 1, 1, 2], len(payments)), unit="D")

# --- Plant data problems (the "answer key") ---
issues = {}

# 1. Double-posted payments (same device, date, amount, new payment_id)
dupes = payments.sample(frac=0.01, random_state=2).copy()
dupes["payment_id"] = range(payments.payment_id.max() + 1,
                            payments.payment_id.max() + 1 + len(dupes))
payments = pd.concat([payments, dupes], ignore_index=True)
issues["duplicate_payments"] = len(dupes)

# 2. Orphan device IDs in payments
idx = payments.sample(frac=0.003, random_state=3).index
payments.loc[idx, "device_id"] = rng.integers(900000, 999999, len(idx))
issues["orphan_device_payments"] = len(idx)

# 3. Late-arriving records
idx = payments.sample(frac=0.02, random_state=4).index
payments.loc[idx, "loaded_at"] += pd.to_timedelta(rng.integers(10, 31, len(idx)), unit="D")
issues["late_arriving_payments"] = len(idx)

# 4. Negative amounts (unflagged reversals)
idx = payments.sample(frac=0.001, random_state=5).index
payments.loc[idx, "amount"] *= -1
issues["negative_amounts"] = len(idx)

# 5. Messy region names
idx = customers.sample(frac=0.05, random_state=6).index
customers.loc[idx, "region"] = customers.loc[idx, "region"].map(
    lambda r: rng.choice([r.lower(), r.upper() + " ", r[:3]]))
issues["messy_region_names"] = len(idx)

# 6. Missing phone numbers
idx = customers.sample(frac=0.03, random_state=7).index
customers.loc[idx, "phone"] = None
issues["null_phones"] = len(idx)

# --- Save ---
for name, df in {"regions": regions, "agents": agents, "customers": customers,
                 "devices": devices, "payments": payments}.items():
    df.to_csv(f"data/raw/{name}.csv", index=False)

with open("scripts/planted_issues.json", "w") as f:
    json.dump(issues, f, indent=2)

print({k: len(v) for k, v in {"customers": customers, "devices": devices,
                              "payments": payments}.items()})