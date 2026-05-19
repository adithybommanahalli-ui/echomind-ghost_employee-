import logging
import re
from datetime import datetime

from bson import ObjectId

from app.database.mongo import employees_col, incidents_col
from app.utils.datetime_utils import to_iso

logger = logging.getLogger(__name__)


def serialize_employee(doc: dict) -> dict:
    if not doc:
        return doc
    result = dict(doc)
    if "_id" in result:
        result["id"] = str(result.pop("_id"))
    for field in ("departedAt", "knowledgePreservedAt", "lastActive"):
        if field in result and isinstance(result[field], datetime):
            result[field] = to_iso(result[field])
    return result


async def get_employees(status: str | None = None, department: str | None = None) -> dict:
    try:
        query: dict = {}
        if status:
            query["status"] = status
        if department:
            query["department"] = department
        total = await employees_col.count_documents(query)
        docs = await employees_col.find(query).to_list(500)
        return {
            "employees": [serialize_employee(d) for d in docs],
            "total": total,
        }
    except Exception as e:
        logger.warning("get_employees failed: %s", e)
        return {"employees": [], "total": 0}


async def get_employee_by_id(employee_id: str) -> dict | None:
    try:
        doc = await employees_col.find_one({"_id": ObjectId(employee_id)})
        return serialize_employee(doc) if doc else None
    except Exception as e:
        logger.warning("get_employee_by_id failed: %s", e)
        return None


async def get_employee_with_incidents(employee_id: str) -> dict | None:
    employee = await get_employee_by_id(employee_id)
    if not employee:
        return None
    name = employee.get("name", "")
    try:
        resolved = await incidents_col.find(
            {"resolvedBy": {"$regex": re.escape(name.split(",")[0]), "$options": "i"}}
        ).to_list(50)
        from app.services.incident_service import serialize_incident

        return {
            "employee": employee,
            "resolvedIncidents": [serialize_incident(i) for i in resolved],
        }
    except Exception as e:
        logger.warning("get_employee_with_incidents failed: %s", e)
        return {"employee": employee, "resolvedIncidents": []}


async def get_alumni() -> dict:
    return await get_employees(status="alumni")
