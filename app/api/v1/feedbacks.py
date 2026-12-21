from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.schemas.feedback import FeedbackCreate, FeedbackRead
from app.services.feedback_service import create_feedback as save_feedback, list_feedbacks as fetch_feedbacks


router = APIRouter(prefix="/feedbacks", tags=["feedbacks"])


def get_session():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@router.post("", response_model=FeedbackRead, status_code=201)
def create_feedback(feedback: FeedbackCreate, session: Session = Depends(get_session)) -> FeedbackRead:
    return save_feedback(session, feedback)


@router.get("", response_model=list[FeedbackRead])
def list_feedbacks(session: Session = Depends(get_session)) -> list[FeedbackRead]:
    return fetch_feedbacks(session)

