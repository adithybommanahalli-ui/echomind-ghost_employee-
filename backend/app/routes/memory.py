import logging
from collections import defaultdict

from fastapi import APIRouter, Query

from app.database.mongo import employees_col, incidents_col, memory_logs_col
from app.services import memory_service
from app.utils.datetime_utils import to_iso, utc_now
from app.utils.response import error, success

logger = logging.getLogger(__name__)
router = APIRouter()

CATEGORY_TAGS = {
    "deployment": ["deployment", "docker", "ci-cd", "nginx"],
    "auth": ["auth", "jwt", "security", "oauth"],
    "database": ["postgresql", "redis", "database", "connection-pool"],
    "billing": ["billing", "stripe", "payments", "webhook"],
    "infra": ["s3", "cors", "cdn", "infrastructure", "aws"],
}


@router.get("/memory/timeline")
async def memory_timeline(limit: int = Query(50, ge=1, le=200)):
    try:
        items = await memory_service.get_memory_timeline(limit)
        return success(data={"items": items}, message="Memory timeline retrieved")
    except Exception as e:
        logger.exception("Memory timeline failed: %s", e)
        return error(message=str(e), status_code=500)


@router.get("/memory/graph")
async def memory_graph():
    try:
        nodes = []
        edges = []
        node_ids: set[str] = set()

        incidents = await incidents_col.find().limit(50).to_list(50)
        employees = await employees_col.find().limit(20).to_list(20)
        memories = await memory_logs_col.find().limit(30).to_list(30)

        for inc in incidents:
            nid = str(inc["_id"])
            if nid not in node_ids:
                node_ids.add(nid)
                tags = inc.get("tags", [])
                nodes.append(
                    {
                        "id": nid,
                        "label": inc.get("title", "")[:40],
                        "type": "incident",
                        "weight": 1.0 if inc.get("severity") == "critical" else 0.7,
                        "connections": len(tags),
                    }
                )
            for tag in tags[:3]:
                tag_id = f"tag-{tag}"
                if tag_id not in node_ids:
                    node_ids.add(tag_id)
                    nodes.append(
                        {
                            "id": tag_id,
                            "label": tag,
                            "type": "tag",
                            "weight": 0.5,
                            "connections": 1,
                        }
                    )
                edges.append({"source": nid, "target": tag_id, "strength": 0.6})

        for emp in employees:
            eid = str(emp["_id"])
            if eid not in node_ids:
                node_ids.add(eid)
                nodes.append(
                    {
                        "id": eid,
                        "label": emp.get("name", ""),
                        "type": "employee",
                        "weight": (emp.get("knowledgeScore", 50) or 50) / 100,
                        "connections": len(emp.get("expertiseTags", [])),
                    }
                )

        emp_incident_links: dict[str, int] = defaultdict(int)
        for inc in incidents:
            resolver = inc.get("resolvedBy", "")
            for emp in employees:
                if emp.get("name", "").split(",")[0] in resolver:
                    emp_incident_links[str(emp["_id"])] += 1
                    edges.append(
                        {
                            "source": str(emp["_id"]),
                            "target": str(inc["_id"]),
                            "strength": 0.8,
                        }
                    )

        for mem in memories:
            mid = mem.get("id", str(mem.get("_id", "")))
            if mid and mid not in node_ids:
                node_ids.add(mid)
                nodes.append(
                    {
                        "id": mid,
                        "type": mem.get("type", "memory"),
                        "label": (mem.get("content", ""))[:30],
                        "weight": mem.get("importance", 0.5),
                        "connections": 1,
                    }
                )
            rel = mem.get("relatedIncidentId")
            if rel:
                edges.append({"source": mid, "target": rel, "strength": 0.7})

        if not nodes:
            nodes = [
                {
                    "id": "root",
                    "label": "EchoMind",
                    "type": "system",
                    "weight": 1.0,
                    "connections": 0,
                }
            ]

        return success(
            data={
                "nodes": nodes,
                "edges": edges,
                "stats": {
                    "totalNodes": len(nodes),
                    "totalEdges": len(edges),
                    "memoriesStored": len(memories),
                },
            },
            message="Memory graph retrieved",
        )
    except Exception as e:
        logger.exception("Memory graph failed: %s", e)
        return success(
            data={
                "nodes": [
                    {
                        "id": "root",
                        "label": "EchoMind",
                        "type": "system",
                        "weight": 1.0,
                        "connections": 0,
                    }
                ],
                "edges": [],
                "stats": {"totalNodes": 1, "totalEdges": 0, "memoriesStored": 0},
            },
            message="Minimal graph returned",
        )


@router.get("/memory/stats")
async def memory_stats():
    try:
        total = await memory_logs_col.count_documents({})
        last_doc = await memory_logs_col.find_one(sort=[("timestamp", -1)])

        breakdown = {cat: 0 for cat in CATEGORY_TAGS}
        incidents = await incidents_col.find().to_list(100)
        for inc in incidents:
            tags = [t.lower() for t in inc.get("tags", [])]
            for cat, keywords in CATEGORY_TAGS.items():
                if any(k in tags for k in keywords):
                    breakdown[cat] += 1

        return success(
            data={
                "totalMemories": total,
                "lastUpdated": to_iso(last_doc.get("timestamp")) if last_doc else to_iso(utc_now()),
                "categoryBreakdown": breakdown,
            },
            message="Memory stats retrieved",
        )
    except Exception as e:
        logger.exception("Memory stats failed: %s", e)
        return error(message=str(e), status_code=500)
