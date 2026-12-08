import csv

INPUT = "results/asr_safety_comparison.csv"
OUTPUT = "results/error_analysis.csv"

assessments = {
    "S01": ("ALLERGY_CONTEXT_LOST", "Potential semantic error"),
    "S02": ("ALLERGY_MEANING_CHANGED", "Potential semantic error"),
    "S07": ("ALLERGEN_CORRUPTED", "Potential semantic error"),
    "S10": ("MEDICATION_CORRUPTED", "Potential semantic error"),
    "S12": ("MEDICATION_STATUS_CHANGED", "Needs audio verification"),
    "S13": ("MEDICATION_CORRUPTED", "Potential semantic error"),
    "S16": ("POSSIBLE_FALSE_POSITIVE", "Rule needs correction"),
    "S19": ("ALLERGY_CONTEXT_LOST", "Potential semantic error"),
}

with open(INPUT, newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

with open(OUTPUT, "w", newline="", encoding="utf-8") as f:
    fields = [
        "id",
        "original_text",
        "asr_transcript",
        "initial_observation",
        "assessment",
        "audio_verified",
        "final_error"
    ]

    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()

    for row in rows:
        sample_id = row["id"]

        if sample_id not in assessments:
            continue

        observation, assessment = assessments[sample_id]

        writer.writerow({
            "id": sample_id,
            "original_text": row["original_text"],
            "asr_transcript": row["asr_transcript"],
            "initial_observation": observation,
            "assessment": assessment,
            "audio_verified": "Pending",
            "final_error": "Pending"
        })

print("Saved:", OUTPUT)
print("Flagged recordings:", len(assessments))
