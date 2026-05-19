from pydantic import BaseModel
from typing import List, Optional


class EmployeeCreate(BaseModel):
    name: str
    role: str
    team: str
    department: str
    expertiseTags: List[str] = []
    status: str = "active"
