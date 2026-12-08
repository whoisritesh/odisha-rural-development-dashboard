import os
import numpy as np
import pandas as pd

np.random.seed(42)

# Odisha's 30 districts mapped to their 3 Revenue Divisions
DISTRICTS = [
    # Central Division (Coastal & East-Central)
    ("Cuttack", "Central", 26.2), ("Khordha", "Central", 22.5), ("Puri", "Central", 17.0),
    ("Jagatsinghpur", "Central", 11.4), ("Kendrapara", "Central", 14.4), ("Jajpur", "Central", 18.3),
    ("Bhadrak", "Central", 15.1), ("Baleshwar", "Central", 23.2), ("Mayurbhanj", "Central", 25.2),
    ("Nayagarh", "Central", 9.6),
    # Northern Division (Industrial & West-Central)
    ("Sambalpur", "Northern", 10.4), ("Sundargarh", "Northern", 20.9), ("Jharsuguda", "Northern", 5.8),
    ("Bargarh", "Northern", 14.8), ("Balangir", "Northern", 16.5), ("Subarnapur", "Northern", 6.1),
    ("Anugul", "Northern", 12.7), ("Dhenkanal", "Northern", 11.9), ("Kendujhar", "Northern", 18.0),
    ("Deogarh", "Northern", 3.1),
    # Southern Division (KBK & South)
    ("Ganjam", "Southern", 35.3), ("Gajapati", "Southern", 5.8), ("Kandhamal", "Southern", 7.3),
    ("Baudh", "Southern", 4.4), ("Koraput", "Southern", 13.8), ("Malkangiri", "Southern", 6.1),
    ("Nabarangpur", "Southern", 12.2), ("Rayagada", "Southern", 9.7), ("Kalahandi", "Southern", 15.8),
    ("Nuapada", "Southern", 6.1)
]

rows = []
for fy in ["FY 2024-25", "FY 2025-26"]:
    fy_boost = 4.5 if fy == "FY 2025-26" else 0.0
    for district, division, pop_lakhs in DISTRICTS:
        # Base regional variance
        if division == "Central":
            base_infra = np.random.uniform(76, 92)
            base_fin = np.random.uniform(82, 95)
        elif division == "Northern":
            base_infra = np.random.uniform(68, 86)
            base_fin = np.random.uniform(76, 90)
        else:  # Southern (KBK focus)
            base_infra = np.random.uniform(58, 78)
            base_fin = np.random.uniform(72, 88)

        houses_target = int(pop_lakhs * np.random.uniform(1100, 1450))
        houses_completed = int(houses_target * min(0.98, (base_infra + fy_boost) / 100))

        piped_water_pct = round(min(99.2, base_infra + fy_boost + np.random.uniform(-4, 5)), 1)
        rural_roads_km = round(pop_lakhs * np.random.uniform(35, 55), 1)

        shg_groups = int(pop_lakhs * np.random.uniform(240, 320))
        shg_credit_cr = round(shg_groups * np.random.uniform(0.035, 0.055), 2)

        budget_allocated_cr = round(pop_lakhs * np.random.uniform(18, 26), 2)
        utilization_pct = round(min(99.5, base_fin + (fy_boost * 0.6) + np.random.uniform(-3, 4)), 1)
        funds_disbursed_cr = round(budget_allocated_cr * (utilization_pct / 100), 2)

        dbt_success_pct = round(min(99.8, np.random.uniform(91.5, 98.9) + (fy_boost * 0.2)), 1)

        rows.append({
            "Financial_Year": fy,
            "District": district,
            "Division": division,
            "Rural_Pop_Lakhs": pop_lakhs,
            "Houses_Target": houses_target,
            "Houses_Completed": houses_completed,
            "Piped_Water_Coverage_Pct": piped_water_pct,
            "Rural_Roads_Built_Km": rural_roads_km,
            "Active_SHGs": shg_groups,
            "SHG_Credit_Mobilized_Cr": shg_credit_cr,
            "Budget_Allocated_Cr": budget_allocated_cr,
            "Funds_Disbursed_Cr": funds_disbursed_cr,
            "DBT_Success_Rate_Pct": dbt_success_pct
        })

os.makedirs("data", exist_ok=True)
df = pd.DataFrame(rows)
df.to_csv("data/odisha_rural_dev_raw.csv", index=False)
print(f"Generated {len(df)} records across {df['District'].nunique()} districts.")
