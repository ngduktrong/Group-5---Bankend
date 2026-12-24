import json

from app.db.seed import SAMPLE_TOPICS
from app.services.topic_classifier import DEFAULT_TOPIC, KEYWORDS_FILE, classify


def test_classify_project_topic() -> None:
    text = "Deadline task sprint của dự án quá tải"

    assert classify(text) == "Dự án"


def test_classify_mentor_topic() -> None:
    text = "Mentor hướng dẫn đào tạo và review code"

    assert classify(text) == "Mentor"


def test_classify_schedule_topic() -> None:
    text = "Lịch làm việc và giờ nghỉ phép"

    assert classify(text) == "Lịch học"


def test_classify_facility_topic() -> None:
    text = "Máy tính và wifi trong văn phòng bị hỏng"

    assert classify(text) == "Cơ sở vật chất"


def test_classify_returns_other_when_no_topic_matches() -> None:
    text = "Hôm nay thời tiết rất đẹp"

    assert classify(text) == "Khác"


def test_classify_recognizes_topic_names() -> None:
    assert classify("Mentor rất nhiệt tình với cả nhóm") == "Mentor"
    assert classify("Mong nhóm được báo lịch học sớm hơn") == "Lịch học"


def test_classify_topic_name_returns_that_topic() -> None:
    for topic in SAMPLE_TOPICS:
        assert classify(topic) == topic


def test_keyword_topics_match_seed_topics() -> None:
    keyword_topics = json.loads(KEYWORDS_FILE.read_text(encoding="utf-8"))

    assert {*keyword_topics, DEFAULT_TOPIC} == set(SAMPLE_TOPICS)


def test_classify_prefers_longer_keyword() -> None:
    assert classify("Phòng họp cách âm kém") == "Cơ sở vật chất"


def test_classify_text_without_accents() -> None:
    assert classify("phong hoc hoi toi") == "Cơ sở vật chất"
    assert classify("moi thu deu phu hop") == "Khác"
