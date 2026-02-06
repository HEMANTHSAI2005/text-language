import pandas as pd
import json
import uuid
from datetime import datetime, timezone
import random

# ---------- CONFIG ----------
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "..", "data")

INPUT_CSV = os.path.join(DATA_DIR, "train.csv")
OUTPUT_JSON = os.path.join(DATA_DIR, "dataset_10k.json")

TARGET_SIZE = 10_000

# ---------- LOAD DATA ----------
df = pd.read_csv(INPUT_CSV)

# remove empty / duplicate comments
df = df.dropna(subset=["comment_text"])
df = df.drop_duplicates(subset=["comment_text"])

# ---------- SPLIT SAFE / HARMFUL ----------
harmful_df = df[
    (df["toxic"] == 1) |
    (df["severe_toxic"] == 1) |
    (df["obscene"] == 1) |
    (df["threat"] == 1) |
    (df["insult"] == 1) |
    (df["identity_hate"] == 1)
]

safe_df = df[
    (df["toxic"] == 0) &
    (df["severe_toxic"] == 0) &
    (df["obscene"] == 0) &
    (df["threat"] == 0) &
    (df["insult"] == 0) &
    (df["identity_hate"] == 0)
]

# ---------- SAMPLE BALANCED ----------
safe_sample = safe_df.sample(n=5000, random_state=42)
harmful_sample = harmful_df.sample(n=5000, random_state=42)

# ---------- MERGE & SHUFFLE ----------
df = pd.concat([safe_sample, harmful_sample])
df = df.sample(frac=1, random_state=42).reset_index(drop=True)


# ---------- HELPERS ----------
def derive_labels(row):
    secondary = []
    if row["toxic"]: secondary.append("toxicity")
    if row["severe_toxic"]: secondary.append("severe_toxicity")
    if row["obscene"]: secondary.append("obscene_language")
    if row["threat"]: secondary.append("threat")
    if row["insult"]: secondary.append("harassment")
    if row["identity_hate"]: secondary.append("hate_speech")

    primary = "harmful" if secondary else "safe"

    if "threat" in secondary or "severe_toxicity" in secondary:
        severity = "high"
    elif secondary:
        severity = "medium"
    else:
        severity = "low"

    return primary, secondary, severity


def generate_notes(primary, secondary):
    if primary == "safe":
        return random.choice([
            "Neutral or constructive language",
            "No abusive or harmful intent detected",
            "General discussion or opinion",
            "Benign user-generated content"
        ])
    else:
        if "hate_speech" in secondary:
            return "Identity-based hateful content"
        if "threat" in secondary:
            return "Threatening language targeting an individual or group"
        if "harassment" in secondary:
            return "Personal attack or insulting language"
        if "obscene_language" in secondary:
            return "Use of obscene or profane language"
        return "Toxic or abusive expression"


# ---------- BUILD DATASET ----------
output = []

for _, row in df.iterrows():
    primary, secondary, severity = derive_labels(row)

    record = {
        "id": f"WS-{uuid.uuid4().hex[:8].upper()}",
        "text": row["comment_text"].strip(),
        "url": None,
        "primary_label": primary,
        "secondary_labels": secondary,
        "severity": severity,
        "context": "social_media",
        "language": "en",
        "target_demographic": "adults",
        "contains_pii": False,
        "requires_context": False,
        "is_sarcasm": False,
        "is_borderline": False,
        "cultural_context": "global",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "source": "kaggle_jigsaw_dataset",
        "annotator_id": "AUTO",
        "annotation_confidence": 0.95,
        "notes": generate_notes(primary, secondary)
    }

    output.append(record)

# ---------- SAVE ----------
with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"✅ Generated {len(output)} unique records → {OUTPUT_JSON}")
