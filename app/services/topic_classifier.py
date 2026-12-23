import json
from pathlib import Path


KEYWORDS_FILE = (
    Path(__file__).resolve().parent.parent
    / "core"
    / "topic_keywords.json"
)
DEFAULT_TOPIC = "Khác"


def classify(text: str) -> str:
    """Classify feedback text based on the topic keyword file."""

    if not isinstance(text, str):
        return DEFAULT_TOPIC

    normalized_text = text.strip().casefold()
    if not normalized_text:
        return DEFAULT_TOPIC

    with KEYWORDS_FILE.open("r", encoding="utf-8") as file:
        topic_keywords: dict[str, list[str]] = json.load(file)

    best_topic = DEFAULT_TOPIC
    best_match_count = 0

    for topic, keywords in topic_keywords.items():
        match_count = sum(
            1
            for keyword in keywords
            if keyword.casefold() in normalized_text
        )

        if match_count > best_match_count:
            best_topic = topic
            best_match_count = match_count

    return best_topic