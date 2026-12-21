from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.feedback import FeedbackCreate, FeedbackResponse
from app.services.feedback_service import create_feedback


router = APIRouter(
    prefix="/api/feedbacks",
    tags=["Feedbacks"],
)


@router.post(
    "",
    response_model=FeedbackResponse,
    status_code=status.HTTP_201_CREATED,
)
def submit_feedback(
    data: FeedbackCreate,
    db: Session = Depends(get_db),
):
    return create_feedback(db, data)
