from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.topic import TopicCreate, TopicRead
from app.services.topic_service import (
    create_topic as save_topic,
    delete_topic as remove_topic,
    list_topics as fetch_topics,
)


router = APIRouter(prefix="/topics", tags=["topics"])


@router.post("", response_model=TopicRead, status_code=status.HTTP_201_CREATED)
def create_topic(topic: TopicCreate, session: Session = Depends(get_db)) -> TopicRead:
    try:
        return save_topic(session, topic)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@router.get("", response_model=list[TopicRead])
def list_topics(session: Session = Depends(get_db)) -> list[TopicRead]:
    return fetch_topics(session)


@router.delete("/{topic_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_topic(topic_id: int, session: Session = Depends(get_db)) -> Response:
    if not remove_topic(session, topic_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Topic not found",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)

