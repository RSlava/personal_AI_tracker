from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import datetime


class CardCreate(BaseModel):
    title: str
    description: Optional[str] = ""
    due_date: Optional[datetime] = None
    position: Optional[int] = None

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Title must not be empty")
        return v.strip()

    @field_validator("position")
    @classmethod
    def position_non_negative(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and v < 0:
            raise ValueError("Position must be non-negative")
        return v


class CardUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    position: Optional[int] = None
    column_id: Optional[int] = None

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and not v.strip():
            raise ValueError("Title must not be empty")
        return v.strip() if v else v

    @field_validator("position")
    @classmethod
    def position_non_negative(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and v < 0:
            raise ValueError("Position must be non-negative")
        return v


class CardOut(BaseModel):
    id: int
    column_id: int
    title: str
    description: str
    due_date: Optional[datetime] = None
    position: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
