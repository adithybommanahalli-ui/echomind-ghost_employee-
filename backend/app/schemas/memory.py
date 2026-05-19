from pydantic import BaseModel
from typing import List, Optional


class MemoryTimelineItem(BaseModel):
    id: str
    type: str
    content: str
    relatedIncidentId: Optional[str] = None
    relatedEmployee: Optional[str] = None
    timestamp: str
    importance: float


class GraphNode(BaseModel):
    id: str
    label: str
    type: str
    weight: float
    connections: int


class GraphEdge(BaseModel):
    source: str
    target: str
    strength: float


class MemoryGraph(BaseModel):
    nodes: List[GraphNode]
    edges: List[GraphEdge]
    stats: dict
