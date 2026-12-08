import csv
import re

MEDICAL_TERMS = [
    "penicillin", "metformin", "insulin", "aspirin",
    "amoxicillin", "cetirizine", "paracetamol",
    "latex", "sulfa drugs", "medicine", "medication",
    "drug", "dose"
]

ALLERGY_TERMS = ["allergy", "allergies", "allergic"]

NEGATION_TERMS = [
    "no", "not", "don't", "doesn't", "never",
    "ledu", "kaadu", "vadatledu", "teesukovatledu",
    "ledho"
]

UNCERTAINTY_TERMS = [
    "not sure", "don't know", "unknown",
    "teliyadu", "gurthu ledu"
]


def find_matches(text, terms):
    text = text.lower()
    return [
        term for term in terms
        if re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text)
    ]


def analyze_transcript(transcript):
    medical = find_matches(transcript, MEDICAL_TERMS)
    allergy = find_matches(transcript, ALLERGY_TERMS)
    negation = find_matches(transcript, NEGATION_TERMS)
    uncertainty = find_matches(transcript, UNCERTAINTY_TERMS)

    flags = []

    if medical:
        flags.append("MEDICAL_TERM_MENTIONED")
    if allergy:
        flags.append("ALLERGY_CONTEXT_MENTIONED")
    if negation:
        flags.append("NEGATION_PRESENT_REVIEW_SCOPE")
    if uncertainty:
        flags.append("UNCERTAINTY_PRESENT")

    return {
        "risk_flag": bool(flags),
        "review_flags": flags
    }


def evaluate_dataset():
    input_file = "data/scripts/gold_labels.csv"
    output_file = "results/rule_coverage.csv"

    results = []

    with open(input_file, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            prediction = analyze_transcript(row["spoken_text"])
            expected = row["expected_risk"].strip().lower() == "true"

            results.append({
                "id": row["id"],
                "spoken_text": row["spoken_text"],
                "expected_risk": expected,
                "predicted_risk": prediction["risk_flag"],
                "review_flags": "; ".join(prediction["review_flags"])
            })

    tp = sum(r["expected_risk"] and r["predicted_risk"] for r in results)
    tn = sum(not r["expected_risk"] and not r["predicted_risk"] for r in results)
    fp = sum(not r["expected_risk"] and r["predicted_risk"] for r in results)
    fn = sum(r["expected_risk"] and not r["predicted_risk"] for r in results)

    with open(output_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    print("Total sentences:", len(results))
    print("True positives:", tp)
    print("True negatives:", tn)
    print("False positives:", fp)
    print("False negatives:", fn)
    print("\nIndividual results:")

    for r in results:
        print(
            f"S{int(r['id']):02d}: "
            f"Expected={r['expected_risk']}, "
            f"Predicted={r['predicted_risk']}"
        )

    print("\nSaved:", output_file)


if __name__ == "__main__":
    evaluate_dataset()
