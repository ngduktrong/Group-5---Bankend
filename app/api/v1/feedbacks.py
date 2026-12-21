from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.feedback_repository import FeedbackRepository
from app.schemas.feedback import (
    FeedbackCreate,
    FeedbackRead,
    FeedbackTopicFilterRead,
)
from app.services.feedback_service import list_feedbacks_by_topic


router = APIRouter(prefix="/feedbacks", tags=["feedbacks"])


@router.post("", response_model=FeedbackRead)
def create_feedback(feedback: FeedbackCreate) -> FeedbackRead:
    return FeedbackRead(id=1, **feedback.model_dump())


@router.get("", response_model=list[FeedbackRead])
def list_feedbacks() -> list[FeedbackRead]:
    return []


@router.get("/by-topic", response_model=FeedbackTopicFilterRead)
def list_feedbacks_by_topic_endpoint(
    topic: str = Query(..., min_length=1),
    session: Session = Depends(get_db),
) -> FeedbackTopicFilterRead:
    repository = FeedbackRepository(session)
    return list_feedbacks_by_topic(topic, repository)

