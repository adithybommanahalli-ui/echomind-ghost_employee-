import asyncio
import logging
from collections import defaultdict
from datetime import datetime

from bson import ObjectId

from app.database.mongo import incidents_col
from app.schemas.incident import IncidentCreate
from app.services import memory_service
from app.utils.datetime_utils import to_iso, utc_now

logger = logging.getLogger(__name__)


def serialize_incident(doc: dict) -> dict:
    if not doc:
        return doc
    result = dict(doc)
    if "_id" in result:
        result["id"] = str(result.pop("_id"))
    if "score" in result:
        result.pop("score", None)
    if "createdAt" in result and isinstance(result["createdAt"], datetime):
        result["createdAt"] = to_iso(result["createdAt"])
    if "updatedAt" in result and isinstance(result["updatedAt"], datetime):
        result["updatedAt"] = to_iso(result["updatedAt"])
    if "aiConfidence" not in result:
        result["aiConfidence"] = result.get("aiConfidence", 0.85)
    return result


async def search_similar(query: str, limit: int = 3) -> list:
    try:
        results = (
            await incidents_col.find(
                {"$text": {"$search": query}},
                {"score": {"$meta": "textScore"}},
            )
            .sort([("score", {"$meta": "textScore"})])
            .limit(limit)
            .to_list(limit)
        )
        return [serialize_incident(r) for r in results]
    except Exception as e:
        logger.warning("Text search failed: %s", e)
        try:
            results = (
                await incidents_col.find(
                    {
                        "$or": [
                            {"title": {"$regex": query[:80], "$options": "i"}},
                            {"description": {"$regex": query[:80], "$options": "i"}},
                        ]
                    }
                )
                .limit(limit)
                .to_list(limit)
            )
            return [serialize_incident(r) for r in results]
        except Exception as e2:
            logger.warning("Regex incident search failed: %s", e2)
            return []


async def get_incidents(filters: dict, limit: int, skip: int) -> dict:
    query: dict = {}
    if filters.get("severity"):
        query["severity"] = filters["severity"]
    if filters.get("department"):
        query["department"] = filters["department"]
    if filters.get("tag"):
        query["tags"] = filters["tag"]
    if filters.get("search"):
        try:
            query["$text"] = {"$search": filters["search"]}
        except Exception:
            query["$or"] = [
                {"title": {"$regex": filters["search"], "$options": "i"}},
                {"description": {"$regex": filters["search"], "$options": "i"}},
            ]

    try:
        total = await incidents_col.count_documents(query)
        cursor = incidents_col.find(query).sort("createdAt", -1).skip(skip).limit(limit)
        docs = await cursor.to_list(limit)
        return {
            "incidents": [serialize_incident(d) for d in docs],
            "total": total,
            "limit": limit,
            "skip": skip,
        }
    except Exception as e:
        logger.warning("get_incidents failed: %s", e)
        simple_query = {k: v for k, v in query.items() if k != "$text"}
        total = await incidents_col.count_documents(simple_query or {})
        docs = (
            await incidents_col.find(simple_query or {})
            .sort("createdAt", -1)
            .skip(skip)
            .limit(limit)
            .to_list(limit)
        )
        return {
            "incidents": [serialize_incident(d) for d in docs],
            "total": total,
            "limit": limit,
            "skip": skip,
        }


async def get_incident_by_id(incident_id: str) -> dict | None:
    try:
        doc = await incidents_col.find_one({"_id": ObjectId(incident_id)})
        return serialize_incident(doc) if doc else None
    except Exception as e:
        logger.warning("get_incident_by_id failed: %s", e)
        return None


async def create_incident(data: IncidentCreate) -> dict:
    now = utc_now()
    doc = {
        **data.model_dump(),
        "aiConfidence": 0.85,
        "createdAt": now,
        "updatedAt": now,
    }
    result = await incidents_col.insert_one(doc)
    doc["_id"] = result.inserted_id
    serialized = serialize_incident(doc)
    asyncio.create_task(memory_service.store_incident(serialized))
    return serialized


async def get_timeline() -> list:
    try:
        cursor = incidents_col.find().sort("createdAt", -1)
        docs = await cursor.to_list(500)
        grouped: dict[str, list] = defaultdict(list)
        for doc in docs:
            incident = serialize_incident(doc)
            created = doc.get("createdAt")
            if isinstance(created, datetime):
                date_key = created.strftime("%Y-%m-%d")
            else:
                date_key = str(created)[:10] if created else "unknown"
            grouped[date_key].append(incident)
        return [
            {"date": date, "incidents": incidents}
            for date, incidents in sorted(grouped.items(), reverse=True)
        ]
    except Exception as e:
        logger.warning("get_timeline failed: %s", e)
        return []
