from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class FeedbackCreate(BaseModel):
    content: str = Field(min_length=10, max_length=1000, description="Feedback text; whitespace-only values are rejected.")
    topic: str | None = Field(default=None, max_length=255, description="Optional topic. Send null or omit to skip topic selection.")
    topic_source: Literal["manual"] | None = Field(
        default=None,
        description="Source of the topic. Omit when topic is not supplied; defaults to manual when topic is supplied.",
    )

    model_config = ConfigDict(extra="forbid")

    @field_validator("content")
    @classmethod
    def content_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("content must contain at least one non-whitespace character")
        return value

    @field_validator("topic")
    @classmethod
    def normalize_topic(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None


class InternFeedbackCreate(BaseModel):
    content: str = Field(min_length=10, max_length=1000, description="Intern feedback text.")

    model_config = ConfigDict(extra="forbid")

    @field_validator("content")
    @classmethod
    def content_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("content must contain at least one non-whitespace character")
        return value


class FeedbackResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    content: str
    topic: str | None = None
    created_at: datetime


class FeedbackRead(FeedbackResponse):
    topic_source: Literal["manual", "classified"] | None = None
    updated_at: datetime | None = None


class FeedbackFilterResult(BaseModel):
    items: list[FeedbackRead]
    count: int

