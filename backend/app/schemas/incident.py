from pydantic import BaseModel
from typing import List, Optional


class IncidentCreate(BaseModel):
    title: str
    description: str
    rootCause: str
    resolution: str
    resolvedBy: str
    department: str
    severity: str
    tags: List[str]


class IncidentFilter(BaseModel):
    severity: Optional[str] = None
    department: Optional[str] = None
    tag: Optional[str] = None
    search: Optional[str] = None
