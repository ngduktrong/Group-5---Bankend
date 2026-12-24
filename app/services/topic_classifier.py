import json
import unicodedata
from pathlib import Path


KEYWORDS_FILE = (
    Path(__file__).resolve().parent.parent
    / "core"
    / "topic_keywords.json"
)
DEFAULT_TOPIC = "Khác"


def _remove_accents(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(c for c in decomposed if not unicodedata.combining(c)).replace("đ", "d")


def _find_keywords(text: str, topic_keywords: dict[str, list[str]]) -> dict[str, set[str]]:
    """Return the keywords of each topic that appear in the normalized text."""

    # Góp ý gõ không dấu: chỉ so từ khoá nhiều chữ, vì "họp" bỏ dấu sẽ trùng "phù hợp".
    is_unaccented = _remove_accents(text) == text
    matches: dict[str, set[str]] = {}
    for topic, keywords in topic_keywords.items():
        found = {k for k in map(str.casefold, keywords) if k in text}
        if is_unaccented:
            found |= {
                k for k in map(str.casefold, keywords)
                if " " in k and _remove_accents(k) in text
            }
        matches[topic] = found

    # Bỏ từ khoá nằm trong từ dài hơn: "phòng họp" không tính thêm "họp" của Dự án.
    all_found = set().union(*matches.values())
    return {
        topic: {k for k in found if not any(k != other and k in other for other in all_found)}
        for topic, found in matches.items()
    }


def classify(text: str) -> str:
    """Classify feedback text based on the topic keyword file."""

    if not isinstance(text, str):
        return DEFAULT_TOPIC

    normalized_text = unicodedata.normalize("NFC", text).strip().casefold()
    if not normalized_text:
        return DEFAULT_TOPIC

    with KEYWORDS_FILE.open("r", encoding="utf-8") as file:
        topic_keywords: dict[str, list[str]] = json.load(file)

    best_topic = DEFAULT_TOPIC
    best_match_count = 0

    for topic, found in _find_keywords(normalized_text, topic_keywords).items():
        match_count = len(found)

        if match_count > best_match_count:
            best_topic = topic
            best_match_count = match_count

    return best_topic