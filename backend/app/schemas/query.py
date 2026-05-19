from pydantic import BaseModel
from typing import Optional


class QueryRequest(BaseModel):
    query: str
    userId: Optional[str] = "anonymous"


class FeedbackRequest(BaseModel):
    queryId: str
    wasHelpful: bool
