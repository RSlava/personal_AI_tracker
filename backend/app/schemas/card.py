from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class CardCreate(BaseModel):
    title: str
    description: Optional[str] = ""
    position: Optional[int] = None


class CardUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    position: Optional[int] = None
    column_id: Optional[int] = None


class CardOut(BaseModel):
    id: int
    column_id: int
    title: str
    description: str
    position: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
