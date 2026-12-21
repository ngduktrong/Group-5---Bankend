from sqlalchemy.orm import Session

from app.models.topic import Topic


class TopicRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list(self) -> list[Topic]:
        return self.session.query(Topic).all()

