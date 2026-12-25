from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TopicCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("topic name must not be blank")
        return value


class TopicRead(TopicCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime | None = None

