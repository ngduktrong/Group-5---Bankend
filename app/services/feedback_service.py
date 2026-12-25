from sqlalchemy.orm import Session

from app.models.feedback import Feedback
from app.repositories.feedback_repository import FeedbackRepository
from app.schemas.feedback import FeedbackCreate
from app.services.topic_classifier import classify

def create_feedback(db: Session, data: FeedbackCreate):
    detected_topic = classify(data.content)

    repository = FeedbackRepository(db)
    return repository.create(
        topic=detected_topic,
        content=data.content,
        topic_source="classified",
    )

def list_feedbacks(db: Session) -> list[Feedback]:
    return FeedbackRepository(db).list()


def list_feedbacks_by_topic(db: Session, topic: str) -> list[Feedback]:
    return FeedbackRepository(db).list(topic=topic)