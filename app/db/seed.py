"""Seed sample topics and anonymous feedbacks for local development and testing.

Usage (from the Backend root directory, after running migrations):
    python -m app.db.seed
"""

from datetime import datetime, timezone
from typing import TypedDict

from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models.feedback import Feedback
from app.models.topic import Topic


SAMPLE_TOPICS: tuple[str, ...] = (
    "Cơ sở vật chất",
    "Lịch học",
    "Dự án",
    "Mentor",
    "Khác",
)


class SampleFeedback(TypedDict):
    topic: str | None
    topic_source: str | None
    content: str
    created_at: datetime


SAMPLE_FEEDBACKS: tuple[SampleFeedback, ...] = (
    {
        "topic": "Cơ sở vật chất",
        "topic_source": "manual",
        "content": "Phòng thực tập buổi chiều khá nóng, mong ban quản lý kiểm tra lại điều hòa.",
        "created_at": datetime(2026, 12, 18, 9, 15, tzinfo=timezone.utc),
    },
    {
        "topic": "Lịch học",
        "topic_source": "manual",
        "content": "Lịch họp đồng bộ buổi sáng đôi khi trùng giờ học trên trường, mong điều chỉnh linh hoạt hơn.",
        "created_at": datetime(2026, 12, 19, 8, 30, tzinfo=timezone.utc),
    },
    {
        "topic": "Dự án",
        "topic_source": "manual",
        "content": "Tài liệu mô tả yêu cầu API cần ghi rõ hơn các mã lỗi trả về để nhóm giao diện dễ tích hợp.",
        "created_at": datetime(2026, 12, 20, 10, 45, tzinfo=timezone.utc),
    },
    {
        "topic": "Mentor",
        "topic_source": "manual",
        "content": "Mentor giải thích quy trình làm việc nhóm rất dễ hiểu, mong có thêm thời gian góp ý mã nguồn cuối tuần.",
        "created_at": datetime(2026, 12, 20, 15, 20, tzinfo=timezone.utc),
    },
    {
        "topic": "Khác",
        "topic_source": "manual",
        "content": "Đề xuất nhóm có thêm kênh chia sẻ tài liệu tự học để các thành viên dễ tra cứu lại.",
        "created_at": datetime(2026, 12, 21, 11, 10, tzinfo=timezone.utc),
    },
    {
        "topic": None,
        "topic_source": None,
        "content": "Mong có thêm buổi giao lưu ngắn giữa các nhóm thực tập để học hỏi kinh nghiệm làm việc.",
        "created_at": datetime(2026, 12, 22, 8, 0, tzinfo=timezone.utc),
    },
)


def seed_sample_data(db: Session) -> dict[str, int]:
    """Insert sample topics and feedbacks idempotently.

    Existing topics (matched by name) and feedbacks (matched by exact content)
    are skipped so running the seed script multiple times creates no duplicates.
    """
    existing_topics = {
        name for (name,) in db.query(Topic.name).all()
    }
    topics_added = 0
    for name in SAMPLE_TOPICS:
        if name in existing_topics:
            continue
        db.add(Topic(name=name))
        existing_topics.add(name)
        topics_added += 1

    existing_contents = {
        content for (content,) in db.query(Feedback.content).all()
    }
    feedbacks_added = 0
    for item in SAMPLE_FEEDBACKS:
        if item["content"] in existing_contents:
            continue
        db.add(
            Feedback(
                topic=item["topic"],
                topic_source=item["topic_source"],
                content=item["content"],
                created_at=item["created_at"],
                updated_at=item["created_at"],
            )
        )
        existing_contents.add(item["content"])
        feedbacks_added += 1

    db.commit()
    return {"topics_added": topics_added, "feedbacks_added": feedbacks_added}


def main() -> None:
    db = SessionLocal()
    try:
        result = seed_sample_data(db)
        print(
            f"Seed complete: added {result['topics_added']} topic(s) "
            f"and {result['feedbacks_added']} feedback(s)."
        )
    finally:
        db.close()


if __name__ == "__main__":
    main()
