from sqlalchemy.orm import Session

from app.models.feedback import Feedback


class FeedbackRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list(self, *, topic: str | None = None) -> list[Feedback]:
        query = self.session.query(Feedback)
        if topic is not None:
            query = query.filter(Feedback.topic == topic)
        return query.order_by(Feedback.created_at.desc(), Feedback.id.desc()).all()

    def create(self, *, topic: str | None, content: str, topic_source: str | None) -> Feedback:
        feedback = Feedback(topic=topic, content=content, topic_source=topic_source)
        self.session.add(feedback)
        self.session.commit()
        self.session.refresh(feedback)
        return feedback

