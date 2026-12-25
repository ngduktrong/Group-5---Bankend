from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.feedback import (
    FeedbackCreate,
    FeedbackFilterResult,
    FeedbackRead,
    InternFeedbackCreate,
)
from app.services.feedback_service import (
    create_feedback as save_feedback,
    list_feedbacks as fetch_feedbacks,
    list_feedbacks_by_topic as fetch_feedbacks_by_topic,
)


router = APIRouter(prefix="/feedbacks", tags=["feedbacks"])


@router.post("", response_model=FeedbackRead, status_code=201)
def create_feedback(feedback: FeedbackCreate, session: Session = Depends(get_db)) -> FeedbackRead:
    return save_feedback(session, feedback)


@router.post("/intern", response_model=FeedbackRead, status_code=201)
def submit_intern_feedback(
    feedback: InternFeedbackCreate,
    session: Session = Depends(get_db),
) -> FeedbackRead:
    """Intern submission endpoint: topic is always assigned by the backend."""
    return save_feedback(session, FeedbackCreate(content=feedback.content))


@router.get("/management", response_model=list[FeedbackRead])
def management_feedbacks(session: Session = Depends(get_db)) -> list[FeedbackRead]:
    """Management view: all feedbacks, newest first."""
    return fetch_feedbacks(session)


@router.get("/owner/by-topic", response_model=FeedbackFilterResult)
def owner_feedbacks_by_topic(
    topic: str = Query(min_length=1, max_length=255),
    session: Session = Depends(get_db),
) -> FeedbackFilterResult:
    """Owner view: feedback suggestions belonging to a selected topic."""
    normalized_topic = topic.strip()
    if not normalized_topic:
        raise HTTPException(status_code=422, detail="topic must not be blank")

    feedbacks = fetch_feedbacks_by_topic(session, normalized_topic)
    return FeedbackFilterResult(items=feedbacks, count=len(feedbacks))


@router.get(
    "",
    response_model=list[FeedbackRead],
    summary="List feedbacks (newest first)",
)
def list_feedbacks(session: Session = Depends(get_db)) -> list[FeedbackRead]:
    return fetch_feedbacks(session)


@router.get("/by-topic", response_model=FeedbackFilterResult)
def list_feedbacks_by_topic(
    topic: str = Query(min_length=1, max_length=255),
    session: Session = Depends(get_db),
) -> FeedbackFilterResult:
    normalized_topic = topic.strip()
    if not normalized_topic:
        raise HTTPException(status_code=422, detail="topic must not be blank")

    feedbacks = fetch_feedbacks_by_topic(session, normalized_topic)
    return FeedbackFilterResult(items=feedbacks, count=len(feedbacks))

