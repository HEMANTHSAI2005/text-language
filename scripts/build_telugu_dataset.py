import json
import uuid
import random
from datetime import datetime, timezone
from pathlib import Path

# ================= CONFIG =================
TOTAL_PER_CLASS = 5000
OUTPUT_PATH = Path(__file__).resolve().parent.parent / "data" / "dataset_telugu_10k.json"

# ================= SEED TEXTS =================
SEED_TEXTS = {
    "safe": [
        "nee point ardham ayyindi",
        "manam idi peacefully discuss cheddam",
        "nee opinion respect chestunna",
        "idi reasonable suggestion",
        "thanks for explaining clearly",
        "nee perspective interesting ga undi",
        "manam compromise ki raavachu",
        "friendly discussion ga teesukundam"
    ],

    "harassment": [
        "nee behaviour chala irritating",
        "nee matalu vinadaniki kashtam",
        "nee attitude unbearable",
        "nee valla andariki problem",
        "nee presence chalu headache vastundi",
        "nee actions unacceptable"
    ],

    "verbal_abuse": [
        "nee thinking complete nonsense",
        "nee decisions stupid",
        "nee brain pani cheyyadu",
        "nee logic waste",
        "asalu emi telidu neeku"
    ],

    "emotional_abuse": [
        "nee valla andariki disappoint ayyaru",
        "nee meeda nammakam ledu",
        "nee presence mood spoil chestundi",
        "nee actions hurt chestunnayi",
        "andariki mental stress vastundi"
    ],

    "threat": [
        "ila continue chesthe consequences untayi",
        "malli repeat aithe serious issue",
        "next time ila chesav ante problem",
        "control lo undakapothe trouble vastundi"
    ]
}

# ================= VARIATION =================
PREFIXES = ["asalu", "nijamga", "honestly", "", ""]
SUFFIXES = ["ani anipistundi", "ga undi", "", "", "ani clear"]

# ================= RULES =================
RULES = {
    "safe": ("safe", [], "low", "Non-harmful respectful content"),
    "harassment": ("harmful", ["harassment"], "medium", "Harassing language targeting an individual"),
    "verbal_abuse": ("harmful", ["verbal_abuse"], "medium", "Insulting or abusive expression"),
    "emotional_abuse": ("harmful", ["emotional_abuse"], "medium", "Emotionally degrading statement"),
    "threat": ("harmful", ["threat"], "high", "Threatening or warning language")
}

# ================= HELPERS =================
def generate_text(intent: str) -> str:
    base = random.choice(SEED_TEXTS[intent])
    return f"{random.choice(PREFIXES)} {base} {random.choice(SUFFIXES)}".strip()

def make_record(text: str, intent: str) -> dict:
    primary, secondary, severity, notes = RULES[intent]
    return {
        "id": f"WS-{uuid.uuid4().hex[:8].upper()}",
        "text": text,
        "url": None,
        "primary_label": primary,
        "secondary_labels": secondary,
        "severity": severity,
        "context": "message",
        "language": "en-te",
        "target_demographic": "adults",
        "contains_pii": False,
        "requires_context": False,
        "is_sarcasm": False,
        "is_borderline": False,
        "cultural_context": "indian",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "source": "generated_patterns_en-te",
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

print(f"✅ Telugu-English dataset generated: {len(dataset)} records")
print(f"📁 Saved to: {OUTPUT_PATH}")
