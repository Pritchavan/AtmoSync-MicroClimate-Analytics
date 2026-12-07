
import pandas as pd
from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Dataset path
file_path = BASE_DIR / "reports" / "final_route_recommendations.csv"

# Load dataset
df = pd.read_csv(file_path)

print("===== ATMOSYNC DATA VALIDATION =====")

# 1. Total records
print("\nTotal Records:", len(df))

# 2. Missing values
print("\nTotal Missing Values:", df.isnull().sum().sum())

# 3. Duplicate shipment IDs
print(
    "\nDuplicate Shipment IDs:",
    df["shipment_id"].duplicated().sum()
)

# 4. Recommendation status
print("\nRecommendation Status:")
print(df["recommendation_status"].value_counts())

# 5. Temperature safety
print("\nTemperature Safety:")
print(df["temperature_safety"].value_counts())

# 6. Risk levels
print("\nRisk Level Distribution:")
print(df["risk_level"].value_counts())

# 7. Final validation
checks = {
    "Record count is 283": len(df) == 283,
    "No missing values": not df.isnull().any().any(),
    "No duplicate shipment IDs": not df["shipment_id"].duplicated().any(),
    "All routes are Recommended": (df["recommendation_status"] == "Recommended").all(),
    "All routes are temperature safe": (df["temperature_safety"] == "Safe").all()
}

print("\n===== VALIDATION RESULTS =====")

for check, passed in checks.items():
    print(f"{check}: {'PASS' if passed else 'FAIL'}")

print("\nOverall Status:", "PASSED" if all(checks.values()) else "REQUIRES REVIEW")


# 8. Export validation summary

summary = pd.DataFrame([
    {"Validation Check": check, "Result": "PASS" if passed else "FAIL"}
    for check, passed in checks.items()
])

summary.loc[len(summary)] = {
    "Validation Check": "Overall Status",
    "Result": "PASSED" if all(checks.values()) else "REQUIRES REVIEW"
}

output_path = BASE_DIR / "reports" / "final_validation_summary.csv"

summary.to_csv(output_path, index=False)

print("\nValidation report saved at:", output_path)
