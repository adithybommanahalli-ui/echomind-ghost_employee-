import logging
import uuid
from typing import Optional

from app.config.settings import settings
from app.database.mongo import incidents_col, memory_logs_col
from app.utils.datetime_utils import to_iso, utc_now

logger = logging.getLogger(__name__)

_hindsight_client: Optional[object] = None


def _get_hindsight_client():
    global _hindsight_client
    if _hindsight_client is not None:
        return _hindsight_client
    if not settings.HINDSIGHT_API_KEY:
        return None
    try:
        from hindsight import HindsightClient

        _hindsight_client = HindsightClient(api_key=settings.HINDSIGHT_API_KEY)
        return _hindsight_client
    except Exception as e:
        logger.warning("Hindsight client unavailable: %s", e)
        return None


async def _log_memory(
    memory_type: str,
    content: str,
    related_incident_id: str | None = None,
    related_employee: str | None = None,
    importance: float = 0.5,
    external_id: str | None = None,
) -> str:
    memory_id = external_id or str(uuid.uuid4())
    doc = {
        "id": memory_id,
        "type": memory_type,
        "content": content[:2000],
        "relatedIncidentId": related_incident_id,
        "relatedEmployee": related_employee,
        "timestamp": utc_now(),
        "importance": importance,
    }
    try:
        await memory_logs_col.insert_one(doc)
    except Exception as e:
        logger.warning("Failed to log memory to MongoDB: %s", e)
    return memory_id


async def store_incident(incident: dict) -> str:
    incident_id = str(incident.get("id") or incident.get("_id", ""))
    content = (
        f"INCIDENT: {incident.get('title', '')}. "
        f"ROOT CAUSE: {incident.get('rootCause', '')}. "
        f"RESOLUTION: {incident.get('resolution', '')}. "
        f"RESOLVED BY: {incident.get('resolvedBy', '')}."
    )
    metadata = {
        "type": "incident",
        "id": incident_id,
        "tags": incident.get("tags", []),
        "department": incident.get("department", ""),
    }

    memory_id = str(uuid.uuid4())
    client = _get_hindsight_client()
    if client:
        try:
            if hasattr(client, "store"):
                result = await _run_sync(
                    client.store, content=content, metadata=metadata
                )
                if isinstance(result, dict) and result.get("id"):
                    memory_id = str(result["id"])
                elif isinstance(result, str):
                    memory_id = result
            elif hasattr(client, "add_memory"):
                result = await _run_sync(
                    client.add_memory, text=content, metadata=metadata
                )
                if result:
                    memory_id = str(result)
        except Exception as e:
            logger.warning("Hindsight store_incident failed: %s", e)

    await _log_memory(
        "incident",
        content,
        related_incident_id=incident_id,
        related_employee=incident.get("resolvedBy"),
        importance=0.9,
        external_id=memory_id,
    )
    return memory_id


async def _run_sync(fn, *args, **kwargs):
    import asyncio

    return await asyncio.to_thread(fn, *args, **kwargs)


async def recall_memories(query: str, top_k: int = 5) -> list:
    client = _get_hindsight_client()
    if client:
        try:
            if hasattr(client, "search"):
                results = await _run_sync(client.search, query=query, top_k=top_k)
            elif hasattr(client, "recall"):
                results = await _run_sync(client.recall, query=query, limit=top_k)
            else:
                results = None

            if results:
                return _format_hindsight_results(results)
        except Exception as e:
            logger.warning("Hindsight recall failed: %s", e)

    return await _fallback_recall(query, top_k)


def _format_hindsight_results(results) -> list:
    formatted = []
    items = results if isinstance(results, list) else getattr(results, "memories", [])
    if hasattr(results, "get") and isinstance(results, dict):
        items = results.get("results", results.get("memories", []))

    for item in items[:5]:
        if isinstance(item, dict):
            meta = item.get("metadata", {}) or {}
            formatted.append(
                {
                    "incidentId": meta.get("id") or item.get("incidentId", ""),
                    "title": item.get("title")
                    or meta.get("title")
                    or _extract_title(item.get("content", "")),
                    "resolvedBy": item.get("resolvedBy")
                    or meta.get("resolvedBy", "Unknown"),
                    "confidenceScore": float(
                        item.get("score", item.get("confidenceScore", 0.75))
                    ),
                    "matchReason": item.get("matchReason", "semantic_memory_match"),
                }
            )
    return formatted


def _extract_title(content: str) -> str:
    if content.startswith("INCIDENT:"):
        return content.split(".")[0].replace("INCIDENT:", "").strip()
    return content[:80] if content else "Organizational memory"


async def _fallback_recall(query: str, top_k: int) -> list:
    try:
        cursor = incidents_col.find(
            {"$text": {"$search": query}},
            {"score": {"$meta": "textScore"}},
        ).sort([("score", {"$meta": "textScore"})])
        results = await cursor.limit(top_k).to_list(top_k)
        memories = []
        for doc in results:
            score = doc.get("score", 0.5)
            memories.append(
                {
                    "incidentId": str(doc["_id"]),
                    "title": doc.get("title", ""),
                    "resolvedBy": doc.get("resolvedBy", "Unknown"),
                    "confidenceScore": min(max(float(score) / 10.0, 0.3), 0.99),
                    "matchReason": "mongodb_text_search_fallback",
                }
            )
        return memories
    except Exception as e:
        logger.warning("MongoDB memory fallback failed: %s", e)
        try:
            regex_results = await incidents_col.find(
                {
                    "$or": [
                        {"title": {"$regex": query[:50], "$options": "i"}},
                        {"tags": {"$in": query.lower().split()[:5]}},
                    ]
                }
            ).limit(top_k).to_list(top_k)
            return [
                {
                    "incidentId": str(doc["_id"]),
                    "title": doc.get("title", ""),
                    "resolvedBy": doc.get("resolvedBy", "Unknown"),
                    "confidenceScore": 0.6,
                    "matchReason": "regex_search_fallback",
                }
                for doc in regex_results
            ]
        except Exception as e2:
            logger.warning("Regex fallback failed: %s", e2)
            return []


async def store_interaction(query: str, answer: str) -> str:
    content = f"QUERY: {query}\nANSWER: {answer}"
    metadata = {"type": "interaction", "timestamp": to_iso(utc_now())}

    memory_id = str(uuid.uuid4())
    client = _get_hindsight_client()
    if client:
        try:
            if hasattr(client, "store"):
                result = await _run_sync(
                    client.store, content=content, metadata=metadata
                )
                if isinstance(result, dict) and result.get("id"):
                    memory_id = str(result["id"])
            elif hasattr(client, "add_memory"):
                result = await _run_sync(
                    client.add_memory, text=content, metadata=metadata
                )
                if result:
                    memory_id = str(result)
        except Exception as e:
            logger.warning("Hindsight store_interaction failed: %s", e)

    await _log_memory("interaction", content, importance=0.6, external_id=memory_id)
    return memory_id


async def get_memory_timeline(limit: int = 50) -> list:
    try:
        cursor = memory_logs_col.find().sort("timestamp", -1).limit(limit)
        docs = await cursor.to_list(limit)
        return [
            {
                "id": doc.get("id", str(doc.get("_id", ""))),
                "type": doc.get("type", "unknown"),
                "content": doc.get("content", "")[:500],
                "relatedIncidentId": doc.get("relatedIncidentId"),
                "relatedEmployee": doc.get("relatedEmployee"),
                "timestamp": to_iso(doc.get("timestamp")),
                "importance": doc.get("importance", 0.5),
            }
            for doc in docs
        ]
    except Exception as e:
        logger.warning("get_memory_timeline failed: %s", e)
        return []
