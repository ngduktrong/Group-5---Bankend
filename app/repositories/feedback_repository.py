from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.feedback import Feedback


class FeedbackRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list(self) -> list[Feedback]:
        return self.session.query(Feedback).all()

    def list_by_topic(self, topic: str) -> list[Feedback]:
        return (
            self.session.query(Feedback)
            .filter(Feedback.topic == topic)
            .order_by(Feedback.id.asc())
            .all()
        )

