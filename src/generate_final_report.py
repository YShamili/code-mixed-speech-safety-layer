import os
import pandas as pd
import matplotlib.pyplot as plt

COMPARISON_FILE = "results/asr_safety_comparison.csv"
MANUAL_FILE = "results/error_analysis.csv"

comparison = pd.read_csv(COMPARISON_FILE)
manual = pd.read_csv(MANUAL_FILE)

os.makedirs("results/figures", exist_ok=True)

# Identify automated discrepancy and safety-review cases
comparison["has_discrepancy"] = (
    comparison["asr_error_flags"].fillna("").str.strip() != ""
)

comparison["safety_review_required"] = (
    comparison["safety_review_required"]
    .astype(str).str.lower().isin(["true", "1"])
)

# Match manual records against automated results
automated_ids = set(
    comparison.loc[comparison["has_discrepancy"], "id"].astype(str)
)
manual["id"] = manual["id"].astype(str)
manual["automatically_flagged"] = manual["id"].isin(automated_ids)

# Overall evaluation summary
summary = pd.DataFrame([
    ["Total recordings", len(comparison)],
    ["Automated discrepancies", int(comparison["has_discrepancy"].sum())],
    ["No automated discrepancy", int((~comparison["has_discrepancy"]).sum())],
    ["Safety reviews required", int(comparison["safety_review_required"].sum())],
    ["Manual analysis records", len(manual)],
    ["Manual records also flagged automatically",
     int(manual["automatically_flagged"].sum())],
    ["Manual records not flagged automatically",
     int((~manual["automatically_flagged"]).sum())]
], columns=["metric", "value"])

summary.to_csv("results/final_evaluation_summary.csv", index=False)

# Manual error-analysis category counts
category_counts = (
    manual["initial_observation"]
    .value_counts()
    .rename_axis("error_category")
    .reset_index(name="count")
)

category_counts.to_csv(
    "results/manual_error_category_counts.csv",
    index=False
)

# Chart 1: Overall evaluation
labels = [
    "Automated discrepancies",
    "No automated discrepancy",
    "Safety reviews required"
]

values = [
    int(comparison["has_discrepancy"].sum()),
    int((~comparison["has_discrepancy"]).sum()),
    int(comparison["safety_review_required"].sum())
]

plt.figure(figsize=(8, 5))
bars = plt.bar(labels, values)
plt.title("ASR Safety Evaluation: 20 Recordings")
plt.ylabel("Number of recordings")
plt.xticks(rotation=15, ha="right")
plt.bar_label(bars, padding=3)
plt.tight_layout()
plt.savefig("results/figures/evaluation_overview.png", dpi=200)
plt.close()

# Chart 2: Manual review categories
plt.figure(figsize=(10, 6))
bars = plt.barh(
    category_counts["error_category"],
    category_counts["count"]
)
plt.title("Manual Error Analysis: Reviewed Records")
plt.xlabel("Number of records")
plt.bar_label(bars, padding=3)
plt.tight_layout()
plt.savefig(
    "results/figures/manual_error_categories.png",
    dpi=200
)
plt.close()

print("\n===== FINAL EVALUATION SUMMARY =====")
print(summary.to_string(index=False))

print("\n===== MANUAL ERROR CATEGORIES =====")
print(category_counts.to_string(index=False))

print("\nGenerated files:")
print("results/final_evaluation_summary.csv")
print("results/manual_error_category_counts.csv")
print("results/figures/evaluation_overview.png")
print("results/figures/manual_error_categories.png")
