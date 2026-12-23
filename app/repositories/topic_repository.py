from sqlalchemy.orm import Session

from app.models.topic import Topic


class TopicRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list(self) -> list[Topic]:
        return self.session.query(Topic).order_by(Topic.name.asc(), Topic.id.asc()).all()

    def create(self, *, name: str) -> Topic:
        topic = Topic(name=name)
        self.session.add(topic)
        self.session.commit()
        self.session.refresh(topic)
        return topic

    def delete(self, *, topic_id: int) -> bool:
        topic = self.session.get(Topic, topic_id)
        if topic is None:
            return False

        self.session.delete(topic)
        self.session.commit()
        return True

