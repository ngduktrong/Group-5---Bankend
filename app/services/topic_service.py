from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.topic import Topic
from app.repositories.topic_repository import TopicRepository
from app.schemas.topic import TopicCreate


def list_topics(db: Session) -> list[Topic]:
    return TopicRepository(db).list()


def create_topic(db: Session, data: TopicCreate) -> Topic:
    repository = TopicRepository(db)
    if repository.session.query(Topic).filter(Topic.name == data.name).first():
        raise ValueError("A topic with this name already exists")
    try:
        return repository.create(name=data.name)
    except IntegrityError as exc:
        db.rollback()
        raise ValueError("A topic with this name already exists") from exc


def delete_topic(db: Session, topic_id: int) -> bool:
    return TopicRepository(db).delete(topic_id=topic_id)

