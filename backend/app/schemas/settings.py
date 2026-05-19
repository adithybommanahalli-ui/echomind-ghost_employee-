from pydantic import BaseModel
from typing import List, Optional


class SettingsUpdate(BaseModel):
    fastModel: Optional[str] = None
    smartModel: Optional[str] = None
    dailyTokenBudget: Optional[int] = None
    memoryRetentionDays: Optional[int] = None
    orgName: Optional[str] = None
    departments: Optional[List[str]] = None
