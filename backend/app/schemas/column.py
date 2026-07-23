from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class ColumnCreate(BaseModel):
    title: str
    position: Optional[int] = None


class ColumnUpdate(BaseModel):
    title: Optional[str] = None
    position: Optional[int] = None


class ColumnOut(BaseModel):
    id: int
    board_id: int
    title: str
    position: int
    created_at: datetime

    model_config = {"from_attributes": True}
