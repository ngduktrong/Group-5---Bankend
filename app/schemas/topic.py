from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TopicCreate(BaseModel):
    name: str


class TopicRead(TopicCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime | None = None

