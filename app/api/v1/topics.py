from fastapi import APIRouter

from app.schemas.topic import TopicCreate, TopicRead


router = APIRouter(prefix="/topics", tags=["topics"])


@router.post("", response_model=TopicRead)
def create_topic(topic: TopicCreate) -> TopicRead:
    return TopicRead(id=1, **topic.model_dump())


@router.get("", response_model=list[TopicRead])
def list_topics() -> list[TopicRead]:
    return []

