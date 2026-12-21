from datetime import datetime

from pydantic import BaseModel, ConfigDict


class FeedbackCreate(BaseModel):
    topic: str
    content: str


class FeedbackRead(FeedbackCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime | None = None


class FeedbackTopicFilterRead(BaseModel):
    topic: str
    count: int
    feedbacks: list[FeedbackRead]

