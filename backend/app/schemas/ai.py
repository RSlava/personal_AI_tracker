from pydantic import BaseModel
from typing import Optional, List


class AIAction(BaseModel):
    action_type: str
    description: str
    result: str


class AISuggestRequest(BaseModel):
    prompt: str
    api_base: str = "https://api.openai.com/v1"
    api_key: str
    model: str = "gpt-4o-mini"


class AISuggestResponse(BaseModel):
    reply: str
    actions: List[AIAction] = []
