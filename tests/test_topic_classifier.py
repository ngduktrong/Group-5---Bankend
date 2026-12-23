from app.services.topic_classifier import classify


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


def test_classify_culture_topic() -> None:
    text = "Đồng nghiệp hoà đồng và văn hoá môi trường tốt"

    assert classify(text) == "Văn hoá & Môi trường"


def test_classify_returns_other_when_no_topic_matches() -> None:
    text = "Hôm nay thời tiết rất đẹp"

    assert classify(text) == "khác"
