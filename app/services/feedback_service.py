from app.repositories.feedback_repository import FeedbackRepository
from app.schemas.feedback import FeedbackCreate, FeedbackTopicFilterRead


def create_feedback(data: FeedbackCreate) -> FeedbackCreate:
    return data


def list_feedbacks_by_topic(
    topic: str,
    repository: FeedbackRepository,
) -> FeedbackTopicFilterRead:
    feedbacks = repository.list_by_topic(topic)
    return FeedbackTopicFilterRead(
        topic=topic,
        count=len(feedbacks),
        feedbacks=feedbacks,
    )

