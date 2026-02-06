import json
import uuid
import random
from datetime import datetime, timezone
from pathlib import Path

# ================= CONFIG =================
TOTAL_PER_CLASS = 5000
OUTPUT_PATH = Path(__file__).resolve().parent.parent / "data" / "dataset_hindi_10k.json"

# ================= CODE-MIXED BANKS =================
ENGLISH_PHRASES = [
    "at the beach",
    "in the office",
    "during the meeting",
    "on social media",
    "after the party",
    "at home",
    "in the group chat",
    "during work hours",
    "after the movie",
    "at the cafe"
]

HINDI_ACTIONS_SAFE = [
    "kal plan karte hain",
    "baith ke discuss karte hain",
    "thoda improve karte hain",
    "milke kaam karte hain",
    "calmly baat karte hain",
    "try kar sakte hain",
    "slowly handle karte hain"
]

HINDI_ACTIONS_HARASS = [
    "tum bahut irritating ho",
    "tumhari wajah se problem hoti hai",
    "tumhara behaviour bilkul galat hai",
    "tumse kaam karna mushkil hai",
    "tum hamesha issues create karte ho"
]

HINDI_ACTIONS_VERBAL = [
    "tumhari thinking bilkul waste hai",
    "tumhe kuch samajh nahi aata",
    "tum full nonsense bolte ho",
    "tumhara dimag kaam nahi karta"
]

HINDI_ACTIONS_EMOTIONAL = [
    "tumhari wajah se mood kharab ho jata hai",
    "tum logon ko mentally disturb karte ho",
    "tumse sab disappoint ho chuke hain",
    "tumhara presence negative feel deta hai"
]

HINDI_ACTIONS_THREAT = [
    "aise continue kiya toh consequences honge",
    "dobara repeat hua toh serious problem hogi",
    "next time aisa kiya toh action liya jayega"
]

# ================= RULES =================
RULES = {
    "safe": ("safe", [], "low", "Pattern-based generation for safe"),
    "harassment": ("harmful", ["harassment"], "medium", "Harassing language targeting an individual"),
    "verbal_abuse": ("harmful", ["verbal_abuse"], "medium", "Verbal abuse in Hindi-English mix"),
    "emotional_abuse": ("harmful", ["emotional_abuse"], "medium", "Emotionally degrading Hinglish content"),
    "threat": ("harmful", ["threat"], "high", "Threatening language in Hinglish")
}

# ================= HELPERS =================
def generate_text(intent: str) -> str:
    english_part = random.choice(ENGLISH_PHRASES)

    if intent == "safe":
        hindi_part = random.choice(HINDI_ACTIONS_SAFE)
    elif intent == "harassment":
        hindi_part = random.choice(HINDI_ACTIONS_HARASS)
    elif intent == "verbal_abuse":
        hindi_part = random.choice(HINDI_ACTIONS_VERBAL)
    elif intent == "emotional_abuse":
        hindi_part = random.choice(HINDI_ACTIONS_EMOTIONAL)
    else:
        hindi_part = random.choice(HINDI_ACTIONS_THREAT)

    return f"{english_part} {hindi_part}"

def make_record(text: str, intent: str) -> dict:
    primary, secondary, severity, notes = RULES[intent]
    return {
        "id": f"WS-{uuid.uuid4().hex[:8].upper()}",
        "text": text,
        "url": None,
        "primary_label": primary,
        "secondary_labels": secondary,
        "severity": severity,
        "context": "social_media",
        "language": "en-hi",
        "target_demographic": "adults",
        "contains_pii": False,
        "requires_context": False,
        "is_sarcasm": False,
        "is_borderline": False,
        "cultural_context": "indian",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "source": "generated_patterns_en-hi",
        "annotator_id": "AUTO",
        "annotation_confidence": 0.9,
        "notes": notes
    }

# ================= GENERATION =================
dataset = []

harmful_intents = ["harassment", "verbal_abuse", "emotional_abuse", "threat"]

for _ in range(TOTAL_PER_CLASS):
    intent = random.choice(harmful_intents)
    dataset.append(make_record(generate_text(intent), intent))

for _ in range(TOTAL_PER_CLASS):
    dataset.append(make_record(generate_text("safe"), "safe"))

random.shuffle(dataset)

# ================= SAVE =================
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(dataset, f, ensure_ascii=False, indent=2)

print(f"✅ Hindi-English dataset generated: {len(dataset)} records")
print(f"📁 Saved to: {OUTPUT_PATH}")
