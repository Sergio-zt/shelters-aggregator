from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict


class ReviewCreate(BaseModel):
    author_name: str = Field(min_length=1, max_length=100)
    text: str = Field(min_length=1, max_length=2000)

    model_config = ConfigDict(str_strip_whitespace=True)


class ReviewResponse(BaseModel):
    id: int

    place_id: int | None

    author_name: str
    text: str
    # A new review is "pending" until a moderator approves it
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
