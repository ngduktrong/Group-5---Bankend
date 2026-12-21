from sqlalchemy.orm import Session

from app.models.feedback import Feedback
from app.schemas.feedback import FeedbackCreate


def create_feedback(
    db: Session,
    data: FeedbackCreate
):
    topic = data.topic
    topic_source = data.topic_source
    if topic is None:
        topic_source = None
    elif topic_source is None:
        topic_source = "manual"

    feedback = Feedback(
        content=data.content,
        topic=topic,
        topic_source=topic_source,
    )

    db.add(feedback)
    db.commit()
    db.refresh(feedback)

    return feedback


def list_feedbacks(db: Session) -> list[Feedback]:
    return (
        db.query(Feedback)
        .order_by(Feedback.created_at.desc(), Feedback.id.desc())
        .all()
    )