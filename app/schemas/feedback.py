from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class FeedbackCreate(BaseModel):
    content: str = Field(
        min_length=10,
        max_length=1000,
        description="Feedback text; whitespace-only values are not accepted.",
    )

    model_config = ConfigDict(extra="forbid")

    @field_validator("content", mode="before")
    @classmethod
    def normalize_content(cls, value: object) -> object:
        if not isinstance(value, str):
            return value

        value = value.strip()

        if not value:
            raise ValueError("content must contain at least one non-whitespace character")

        return value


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

