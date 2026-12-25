from sqlalchemy.orm import Session

from app.models.feedback import Feedback
from app.repositories.feedback_repository import FeedbackRepository
from app.schemas.feedback import FeedbackCreate
from app.services.topic_classifier import classify


def create_feedback(
    db: Session,
    data: FeedbackCreate
):
    topic = data.topic
    topic_source = data.topic_source
    if topic is None:
        topic = classify(data.content)
        topic_source = "classified"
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
    return FeedbackRepository(db).list()


def list_feedbacks_by_topic(db: Session, topic: str) -> list[Feedback]:
    return FeedbackRepository(db).list(topic=topic)