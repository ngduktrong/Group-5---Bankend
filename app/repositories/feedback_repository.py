from sqlalchemy.orm import Session

from app.models.feedback import Feedback


class FeedbackRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list(self) -> list[Feedback]:
        return self.session.query(Feedback).all()

