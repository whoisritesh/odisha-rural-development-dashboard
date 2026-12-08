import pandas as pd

DISTRICT_ALIAS_MAP = {
    "angul": "Anugul",
    "anugul": "Anugul",
    "balasore": "Baleshwar",
    "baleshwar": "Baleshwar",
    "baragarh": "Bargarh",
    "bargarh": "Bargarh",
    "bolangir": "Balangir",
    "balangir": "Balangir",
    "boudh": "Baudh",
    "baudh": "Baudh",
    "deogarh": "Deogarh",
    "debagarh": "Deogarh",
    "jajapur": "Jajpur",
    "jajpur": "Jajpur",
    "keonjhar": "Kendujhar",
    "kendujhar": "Kendujhar",
    "khurda": "Khordha",
    "khordha": "Khordha",
    "nabarangapur": "Nabarangpur",
    "nabarangpur": "Nabarangpur",
    "sonepur": "Subarnapur",
    "subarnapur": "Subarnapur",
    "sundergarh": "Sundargarh",
    "sundargarh": "Sundargarh"
}

def load_and_transform(filepath: str = "data/odisha_rural_dev_raw.csv") -> pd.DataFrame:
    df = pd.read_csv(filepath)

    df["District"] = (
        df["District"]
        .str.strip()
        .apply(lambda x: DISTRICT_ALIAS_MAP.get(x.lower(), x.title()))
    )

    df["Housing_Completion_Pct"] = ((df["Houses_Completed"] / df["Houses_Target"]) * 100).round(1)
    df["Fund_Utilization_Pct"] = ((df["Funds_Disbursed_Cr"] / df["Budget_Allocated_Cr"]) * 100).round(1)
    df["Per_Capita_Disbursement_INR"] = ((df["Funds_Disbursed_Cr"] * 1e7) / (df["Rural_Pop_Lakhs"] * 1e5)).round(0)

    df["Rural_Dev_Index"] = (
        0.35 * df["Piped_Water_Coverage_Pct"] +
        0.30 * df["Housing_Completion_Pct"] +
        0.20 * df["Fund_Utilization_Pct"] +
        0.15 * df["DBT_Success_Rate_Pct"]
    ).round(1)

    return df

if __name__ == "__main__":
    clean_df = load_and_transform()
    clean_df.to_csv("data/odisha_rural_dev_clean.csv", index=False)
    print("ETL updated. Unique standardized districts:", clean_df["District"].nunique())
