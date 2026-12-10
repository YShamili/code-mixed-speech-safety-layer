# A Safety Layer for Code-Mixed Speech Recognition in Indian Healthcare Conversations

## 1. Overview

This project explores a lightweight safety-verification layer for Automatic Speech Recognition (ASR) systems handling Indian language-English code-mixed speech in healthcare conversations.

In India, people often communicate using a mixture of their regional language and English, particularly when discussing medical terms, medication names and dosages.

When such speech is converted into text, an ASR system may incorrectly recognize or omit clinically important information.

This project investigates whether a lightweight verification layer can identify potential transcription discrepancies involving allergies, medication names, negation, dosage and uncertainty.

The prototype uses Whisper Small for speech recognition and a rule-based verification layer implemented in Python.

## 2. Why This Idea?

India is a multilingual country, and code-mixing is common in everyday communication. Healthcare conversations are no exception.

For example, a Telugu-speaking patient might say:

- "Naaku fever undi."
- "Morning nunchi headache vastondi."
- "Nenu metformin 500 mg teesukuntunnanu."

People naturally combine their regional language with English words, particularly when discussing medical terminology.

This creates a challenge for speech recognition systems. They may recognize parts of a sentence correctly while missing regional-language expressions or incorrectly recognizing English medical terms.

In healthcare, even a small transcription error involving allergies, medication names or negation could change the meaning of a patient's statement.

The motivation behind this project is to explore how a verification layer can help identify such potentially important errors.

## 3. Problem Statement

Automatic Speech Recognition systems can produce incorrect transcripts when processing code-mixed speech.

Consider:

- "I have a penicillin allergy."
- "I do not have a penicillin allergy."

These statements have opposite meanings. If an ASR system changes or removes the negation, the resulting transcript may be misleading.

This project investigates whether a lightweight verification layer can identify such discrepancies by comparing ASR-generated text against manually prepared reference information.

## 4. Proposed Approach

Instead of training a new speech recognition model, the project uses an existing ASR model and adds a separate verification layer.

The approach consists of:

1. **Speech input:** Synthetic Telugu-English code-mixed speech recordings.
2. **ASR transcription:** Whisper Small converts speech into English text.
3. **Reference comparison:** Generated transcripts are compared against manually prepared gold labels.
4. **Safety verification:** Rule-based checks identify potentially missing or changed clinical information.
5. **Human review:** Suspicious information is flagged for verification against the original speech.

## 5. System Architecture

```text
       Speech Recordings
               |
               v
         Whisper Small
               |
               v
         ASR Transcripts
               |
               v
     Rule-Based Safety Layer
               |
        +------+------+
        |             |
        v             v
   Discrepancy     Clinical
    Detection    Safety Review
        |             |
        +------+------+
               |
               v
        Human Verification
```

The system has two separate functions:

- **Discrepancy detection:** Identifies potential differences between expected clinical information and ASR-generated text.
- **Safety review:** Flags transcripts containing clinical information that should be verified by a human.

## 6. Features

- Medical term verification
- Allergy substance and status checks
- Allergy negation and uncertainty checks
- No Known Drug Allergies (NKDA) phrase handling
- Medication name verification
- Medication-taking status checks
- Dosage and unit verification
- Selected dosage frequency and timing checks
- Uncertainty detection
- Clinical information review flags
- CSV-based evaluation and manual error analysis

The implementation uses keyword matching, regular expressions and predefined rules. It does not provide complete natural-language or clinical understanding.

## 7. Dataset and Experimental Setup

The initial experiment uses 20 synthetic Telugu-English code-mixed speech recordings.

The recordings contain scripted examples covering:

- Allergy reported and denied
- No known drug allergies
- Medication use and non-use
- Medication names and dosage
- Dosage frequency and timing
- Uncertainty
- General conversation

Manually prepared gold labels provide the expected information for each recording.

Whisper Small was used for transcription, with English specified as the target transcription language.

No real patient recordings or medical records were used.

## 8. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main implementation |
| Whisper Small | Speech recognition |
| Pandas | Dataset and CSV processing |
| Regular Expressions | Rule-based text verification |
| Matplotlib | Evaluation visualizations |
| Jupyter Notebook | Dataset preparation and experimentation |
| Kaggle GPU | ASR inference |

## 9. Experimental Results

The initial experiment produced the following results:

| Evaluation measure | Result |
|---|---:|
| Total recordings | 20 |
| Automated discrepancy cases | 8 |
| Recordings without discrepancy flags | 12 |
| Recordings requiring safety review | 17 |
| Manually reviewed records | 9 |
| Manual records also flagged automatically | 8 |
| Manual records not flagged automatically | 1 |

The eight automatically detected discrepancy cases were:

`S01, S02, S07, S09, S10, S12, S13, S19`

### Evaluation Visualization

![Overall evaluation results](results/figures/evaluation_overview.png)

## 10. Observations

The experiment highlighted several important observations:

1. **Allergy context can be lost:** An allergen may be recognized while the fact that it is an allergy is omitted.
2. **Negation can change meaning:** An allergy denial may be converted into a different statement.
3. **Medical terms can be corrupted:** Medication names such as amoxicillin and cetirizine may be incorrectly transcribed.
4. **Medication status requires contextual verification:** "Not taking a medication" and "cannot take a medication" have different meanings.
5. **Dosage frequency can be changed:** A numeric dose may be preserved while the frequency is mistranscribed.
6. **Uncertainty must be distinguished from negation:** Not knowing whether an allergy exists is different from confirming its absence.

These observations demonstrate why checking only for the presence of medical keywords is insufficient.

## 11. Evaluation Interpretation

The eight automated discrepancy cases represent recordings where the current rule-based comparison system identified potential errors.

The 17 safety-review cases represent recordings routed for verification because they contained clinical information or uncertainty.

The nine manually reviewed records include eight cases also flagged automatically and one additional case, S16, where the NKDA phrase was preserved but independent-listener clarity remained unconfirmed.

These results are descriptive findings from a small synthetic dataset. The manual review was conducted on selected candidate cases and does not constitute an independent test set.

The experiment does not establish real-world clinical accuracy or the ability to detect every clinically significant error.

## 12. Scope and Honesty Notes

- The current checks are **reference-based**: `compare_transcripts.py` uses the gold label for each recording. A transcript-only version that operates without an answer key has not yet been implemented.
- The rules were refined while examining these same 20 recordings, including the S09 case. Therefore, the results represent development-stage findings, not independent test performance.
- "Clinically significant" is a working definition used in this project, covering allergy status, negation, medication names and dosage. It has not been reviewed by a healthcare professional.
- A patient-confirmation step using neutral questions and simulated responses is a possible future extension, not an implemented feature.
- The recordings are synthetic rather than real patient conversations. No real patient data was used. Whisper Small was run in a Kaggle GPU notebook rather than through a hosted speech-recognition API.
- The system only flags text for human review. It does not provide medical advice or diagnosis.
- Audio recordings were made by me and are not included in this repository

## 13. Project Structure

```text
code-mixed-speech-safety-layer/
|
├── data/
│   ├── audio/
│   ├── scripts/
│   │   └── gold_labels.csv
│   └── transcripts/
│       ├── asr_transcripts.csv
│       └── asr_transcripts_en.csv
|
├── notebooks/
│   └── 01_asr.ipynb
|
├── src/
│   ├── safety_layer.py
│   ├── compare_transcripts.py
│   ├── error_analysis.py
│   └── generate_final_report.py
|
├── results/
│   ├── asr_safety_comparison.csv
│   ├── error_analysis.csv
│   ├── final_error_summary.csv
│   ├── final_evaluation_summary.csv
│   ├── manual_error_category_counts.csv
│   └── figures/
│       └── evaluation_overview.png
|
└── README.md
```

## 14. Running the Project

### Requirements

- Python 3
- FFmpeg
- Python packages: `pandas`, `matplotlib`, `openai-whisper`

Install the required packages:

```bash
python -m pip install pandas matplotlib openai-whisper
```

Run the ASR comparison using the existing transcripts:

```bash
python src/compare_transcripts.py
```

Generate the evaluation summaries and graph:

```bash
python src/generate_final_report.py
```

Whisper Small was run in a Kaggle GPU notebook. The resulting transcripts are saved in `data/transcripts/`.

## 15. Limitations

1. **Small dataset:** Only 20 synthetic recordings were evaluated.
2. **Synthetic speech:** The recordings do not represent the full diversity of real healthcare conversations.
3. **Rule-based approach:** Keyword matching and regular expressions cannot reliably understand every contextual or semantic variation.
4. **Limited vocabulary:** The system checks a predefined set of medical terms.
5. **Limited dosage patterns:** Only selected units, frequencies and timing expressions are checked.
6. **No independent validation:** The prototype has not been tested on an independently annotated clinical dataset.
7. **Human verification required:** The system cannot independently confirm the correctness of medical information.

## 16. Future Work

Possible directions for further research include:

1. Developing a transcript-only verification layer that does not depend on gold labels.
2. Evaluating the system on an independently annotated dataset.
3. Measuring false positives and missed discrepancies on an independent test set.
4. Expanding the dataset with more speakers and diverse code-mixed utterances.
5. Including additional Indian languages.
6. Improving contextual negation and semantic verification.
7. Supporting a larger medical vocabulary.
8. Evaluating different ASR models and transcription configurations.
9. Exploring lightweight NLP or language-model-based verification.
10. Conducting appropriate privacy, safety and clinical reviews before real-world deployment.
11. Explore camera-based input so that deaf users can sign naturally instead of typing, and apply the same kind of verification checks to the resulting text. (Idea only; not part of this pilot.)

## 17. Conclusion

This project presents an initial prototype of a lightweight safety-verification layer for code-mixed speech recognition in Indian healthcare conversations.

The experiment demonstrates that clinically important information can be omitted or changed in ASR-generated transcripts. The proposed rule-based layer identifies some potential discrepancies and flags clinical information for human review.

The findings highlight the importance of preserving medical context, negation, medication information and uncertainty when processing multilingual speech.

Further research using larger and independently annotated datasets is required to evaluate the reliability and practical usefulness of this approach.
