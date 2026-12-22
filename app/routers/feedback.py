from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.feedback import FeedbackCreate, FeedbackRead, FeedbackResponse
from app.services.feedback_service import create_feedback, list_feedbacks


router = APIRouter(
    prefix="/api/feedbacks",
    tags=["Feedbacks"],
)


@router.get(
    "",
    response_model=list[FeedbackRead],
    summary="List feedbacks (newest first)",
)
def get_feedbacks(
    db: Session = Depends(get_db),
) -> list[FeedbackRead]:
    return list_feedbacks(db)


@router.post(
    "",
    response_model=FeedbackResponse,
    status_code=status.HTTP_201_CREATED,
)
def submit_feedback(
    data: FeedbackCreate,
    db: Session = Depends(get_db),
):
    try:
        feedback = Feedback(
            content=data.content,
            topic=None,
            topic_source=None
        )

        db.add(feedback)
        db.commit()
        db.refresh(feedback)

        return feedback

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Không thể lưu góp ý. Vui lòng thử lại."
        ) 
