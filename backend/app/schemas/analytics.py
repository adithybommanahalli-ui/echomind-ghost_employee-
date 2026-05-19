from pydantic import BaseModel
from typing import List, Optional


class DailyMetric(BaseModel):
    date: str
    totalRequests: int
    fastModelRequests: int
    advancedModelRequests: int
    tokensUsed: int
    estimatedCost: float
    avgLatencyMs: float


class RoutingLogEntry(BaseModel):
    id: str
    queryPreview: str
    selectedModel: str
    modelTier: str
    routingReason: str
    tokensUsed: int
    latencyMs: int
    estimatedCost: float
    timestamp: str


class AnalyticsSummary(BaseModel):
    totalRequests: int
    fastModelPct: float
    totalCostSaved: float
    avgLatencyMs: float
    dailyMetrics: List[DailyMetric]
    routingLog: List[RoutingLogEntry]
