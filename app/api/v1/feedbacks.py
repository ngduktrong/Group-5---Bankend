from fastapi import APIRouter

from app.schemas.feedback import FeedbackCreate, FeedbackRead


router = APIRouter(prefix="/feedbacks", tags=["feedbacks"])


@router.post("", response_model=FeedbackRead)
def create_feedback(feedback: FeedbackCreate) -> FeedbackRead:
    return FeedbackRead(id=1, **feedback.model_dump())


@router.get("", response_model=list[FeedbackRead])
def list_feedbacks() -> list[FeedbackRead]:
    return []

