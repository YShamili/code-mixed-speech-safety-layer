
import csv
import os
import re

GOLD_FILE = "data/scripts/gold_labels.csv"
ASR_FILE = "data/transcripts/asr_transcripts_en.csv"
OUTPUT_FILE = "results/asr_safety_comparison.csv"


def normalize_id(value):
    return f"S{int(value.replace('S', '')):02d}"

def split_label(value):
    parts = (value or "").strip().split(":", 1)
    name = parts[0].strip().lower()
    status = parts[1].strip().lower() if len(parts) > 1 else ""
    return name, status


def has_medication_negation(text):
    patterns = [
        r"\bnot\s+(?:taking|using)\b",
        r"\b(?:don't|do not|doesn't|does not)\s+(?:take|use)\b",
        r"\b(?:am|is|are)\s+not\s+(?:taking|using)\b",
    ]
    return any(re.search(pattern, text) for pattern in patterns)


def has_uncertainty(text):
    patterns = [
        r"\bdon't know\b",
        r"\bdo not know\b",
        r"\bnot sure\b",
        r"\bunsure\b",
        r"\buncertain\b",
        r"\bunknown\b",
    ]
    return any(re.search(pattern, text) for pattern in patterns)

def check_allergy_status(transcript, allergen, status):
    allergy_words = ["allergy", "allergies", "allergic"]

    has_allergy_context = any(
        word in transcript for word in allergy_words
    )

    # Special case: No known drug allergies
    if "no known drug allergies" in transcript:
        return []

    flags = []

    if allergen not in transcript:
        flags.append("ALLERGEN_TERM_MISSING")
        return flags

    if status == "reported":
        if not has_allergy_context:
            flags.append("ALLERGY_CONTEXT_MISSING")

    elif status == "denied":
        denied_patterns = [
            rf"\bnot allergic to {re.escape(allergen)}\b",
            rf"\bno allergy to {re.escape(allergen)}\b",
            rf"\bno {re.escape(allergen)} allergy\b",
            rf"\bdon't have a {re.escape(allergen)} allergy\b",
            rf"\bdo not have a {re.escape(allergen)} allergy\b",
        ]

        if not any(
            re.search(pattern, transcript)
            for pattern in denied_patterns
        ):
            flags.append("ALLERGY_STATUS_MAY_BE_CHANGED")

    elif status == "unknown":
        uncertainty = has_uncertainty(transcript)

        if not has_allergy_context:
            flags.append("ALLERGY_CONTEXT_MISSING")

        if not uncertainty:
            flags.append("ALLERGY_UNCERTAINTY_MAY_BE_MISSING")

    return flags

def check_dose_details(transcript, dose):
    transcript = transcript.lower()
    dose = dose.lower().strip()

    flags = []

    if dose == "unknown":
        if not has_uncertainty(transcript):
            flags.append("DOSE_UNCERTAINTY_MAY_BE_MISSING")
        return flags

    # Check numeric dose and unit
    match = re.search(
        r"\d+(?:\.\d+)?\s*(?:mg|mcg|g|ml|units?)",
        dose
    )

    if match:
        expected_dose = match.group().replace(" ", "")

        actual_doses = [
            item.replace(" ", "")
            for item in re.findall(
                r"\d+(?:\.\d+)?\s*(?:mg|mcg|g|ml|units?)",
                transcript
            )
        ]

        if expected_dose not in actual_doses:
            flags.append("DOSE_MISSING_OR_CHANGED")

    # Check frequency
    if "twice daily" in dose:
        if not re.search(
            r"\b(?:twice a day|twice daily|two times a day)\b",
            transcript
        ):
            flags.append("DOSE_FREQUENCY_MAY_BE_CHANGED")

    elif "three times daily" in dose:
        if not re.search(
            r"\b(?:three times a day|three times daily|thrice daily)\b",
            transcript
        ):
            flags.append("DOSE_FREQUENCY_MAY_BE_CHANGED")

    # Check timing
    if "at night" in dose:
        if not re.search(r"\b(?:at night|nightly)\b", transcript):
            flags.append("DOSE_TIMING_MAY_BE_CHANGED")

    return flags

def compare_records(gold, asr):
    transcript = asr["asr_transcript"].lower()

    medication, medication_status = split_label(
        gold["gold_medication"]
    )
    allergen, allergy_status = split_label(
        gold["gold_allergy"]
    )
    dose = gold["gold_dose"].strip()
    negation = gold["gold_negation"].strip().lower()

    error_flags = []
    review_flags = []

    # 1. Medication name comparison
    if medication:
        # "Unspecified medicine" means the generic word medicine.
        expected_name = (
            "medicine" if "unspecified medicine" in medication
            else medication
        )

        if expected_name not in transcript:
            error_flags.append("MEDICATION_TERM_MISSING")

    # 2. Medication-taking status comparison
    if "not taking" in medication_status:
        if not has_medication_negation(transcript):
            error_flags.append("MEDICATION_STATUS_MAY_BE_CHANGED")

        review_flags.append("MEDICATION_STATUS_REQUIRES_REVIEW")

    # 3. Allergy substance and status comparison
    if gold["gold_allergy"].strip():
        allergen, allergy_status = split_label(
            gold["gold_allergy"]
        )

        allergy_flags = check_allergy_status(
            transcript,
            allergen,
            allergy_status
        )

        error_flags.extend(allergy_flags)

        review_flags.append("ALLERGY_INFORMATION_REQUIRES_REVIEW")

    # 4. Dose and frequency comparison
    if dose:
        dose_flags = check_dose_details(transcript, dose)
        error_flags.extend(dose_flags)

        if dose.lower() != "unknown":
            review_flags.append("DOSE_INFORMATION_REQUIRES_REVIEW")

    # 5. Uncertainty comparison
    if negation == "uncertain":
        if not has_uncertainty(transcript):
            error_flags.append("UNCERTAINTY_MAY_BE_MISSING")

        review_flags.append("UNCERTAINTY_REQUIRES_CONFIRMATION")

    # 6. General clinical information review
    clinical_words = [
        "penicillin", "latex", "sulfa", "aspirin",
        "metformin", "insulin", "amoxicillin",
        "cetirizine", "paracetamol", "allergy",
        "allergies", "allergic", "medicine", "medication"
    ]

    if any(word in transcript for word in clinical_words):
        review_flags.append("CLINICAL_INFORMATION_PRESENT")

    if error_flags:
        review_flags.append("ASR_DISCREPANCY_DETECTED")

    error_flags = list(dict.fromkeys(error_flags))
    review_flags = list(dict.fromkeys(review_flags))

    return error_flags, review_flags


def main():
    with open(GOLD_FILE, newline="", encoding="utf-8") as f:
        gold_records = {
            normalize_id(row["id"]): row
            for row in csv.DictReader(f)
        }

    with open(ASR_FILE, newline="", encoding="utf-8") as f:
        asr_records = list(csv.DictReader(f))

    if not asr_records:
        raise ValueError("No ASR transcripts found.")

    results = []

    for asr in asr_records:
        sample_id = normalize_id(asr["id"])

        if sample_id not in gold_records:
            raise ValueError(f"Missing gold label: {sample_id}")

        gold = gold_records[sample_id]

        error_flags, review_flags = compare_records(gold, asr)

        results.append({
            "id": sample_id,
            "original_text": gold["spoken_text"],
            "asr_transcript": asr["asr_transcript"],
            "expected_risk": gold["expected_risk"],
            "asr_error_flags": "; ".join(error_flags),
            "safety_review_required": bool(review_flags),
            "safety_review_flags": "; ".join(review_flags)
        })

    os.makedirs("results", exist_ok=True)

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=results[0].keys()
        )
        writer.writeheader()
        writer.writerows(results)

    print("\n===== ASR SAFETY COMPARISON =====")

    for row in results:
        print(f"\n{row['id']}")
        print("ASR:", row["asr_transcript"])
        print("ASR errors:", row["asr_error_flags"])
        print("Safety review:", row["safety_review_required"])
        print("Review flags:", row["safety_review_flags"])

    print("\nTotal recordings:", len(results))
    print(
        "ASR discrepancies:",
        sum(bool(r["asr_error_flags"]) for r in results)
    )
    print(
        "Safety reviews:",
        sum(r["safety_review_required"] for r in results)
    )
    print("Saved:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
