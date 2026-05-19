import logging
from collections import defaultdict
from datetime import datetime, timedelta, timezone

from app.database.mongo import analytics_col, queries_col
from app.utils.datetime_utils import to_iso

logger = logging.getLogger(__name__)

FAST_COST_PER_1K = 0.0001
SMART_COST_PER_1K = 0.0008
GPT4_BASELINE_PER_1K = 0.03


def calculate_cost(model_tier: str, tokens: int) -> float:
    rate = FAST_COST_PER_1K if model_tier == "fast" else SMART_COST_PER_1K
    return (tokens / 1000.0) * rate


async def log_runtime(
    model: str,
    tokens: int,
    latency_ms: int,
    model_tier: str,
    query_preview: str = "",
    routing_reason: str = "",
):
    try:
        cost = calculate_cost(model_tier, tokens)
        baseline_cost = (tokens / 1000.0) * GPT4_BASELINE_PER_1K
        saved = max(baseline_cost - cost, 0)
        await analytics_col.insert_one(
            {
                "model": model,
                "modelTier": model_tier,
                "tokensUsed": tokens,
                "latencyMs": latency_ms,
                "estimatedCost": cost,
                "costSaved": saved,
                "queryPreview": query_preview[:100],
                "routingReason": routing_reason,
                "timestamp": datetime.now(timezone.utc),
            }
        )
    except Exception as e:
        logger.warning("log_runtime failed: %s", e)


def _mock_summary() -> dict:
    today = datetime.now(timezone.utc).date()
    daily = []
    for i in range(7):
        d = today - timedelta(days=i)
        daily.append(
            {
                "date": d.isoformat(),
                "totalRequests": 0,
                "fastModelRequests": 0,
                "advancedModelRequests": 0,
                "tokensUsed": 0,
                "estimatedCost": 0.0,
                "avgLatencyMs": 0.0,
            }
        )
    return {
        "totalRequests": 0,
        "fastModelPct": 0.0,
        "totalCostSaved": 0.0,
        "avgLatencyMs": 0.0,
        "dailyMetrics": daily,
        "routingLog": [],
    }


async def get_summary() -> dict:
    try:
        since = datetime.now(timezone.utc) - timedelta(days=30)
        analytics = await analytics_col.find(
            {"timestamp": {"$gte": since}}
        ).to_list(10000)
        queries = await queries_col.find(
            {"createdAt": {"$gte": since}}
        ).to_list(10000)

        total = len(analytics) or len(queries)
        if total == 0:
            return _mock_summary()

        fast_count = sum(1 for a in analytics if a.get("modelTier") == "fast")
        fast_pct = (fast_count / total * 100) if total else 0.0
        total_saved = sum(a.get("costSaved", 0) for a in analytics)
        avg_latency = (
            sum(a.get("latencyMs", 0) for a in analytics) / total if total else 0
        )

        daily_map: dict[str, dict] = defaultdict(
            lambda: {
                "totalRequests": 0,
                "fastModelRequests": 0,
                "advancedModelRequests": 0,
                "tokensUsed": 0,
                "estimatedCost": 0.0,
                "latencySum": 0,
            }
        )
        for a in analytics:
            ts = a.get("timestamp")
            if isinstance(ts, datetime):
                date_key = ts.strftime("%Y-%m-%d")
            else:
                date_key = str(ts)[:10]
            day = daily_map[date_key]
            day["totalRequests"] += 1
            tier = a.get("modelTier", "fast")
            if tier == "fast":
                day["fastModelRequests"] += 1
            else:
                day["advancedModelRequests"] += 1
            day["tokensUsed"] += a.get("tokensUsed", 0)
            day["estimatedCost"] += a.get("estimatedCost", 0)
            day["latencySum"] += a.get("latencyMs", 0)

        daily_metrics = []
        for i in range(30):
            d = (datetime.now(timezone.utc) - timedelta(days=i)).strftime("%Y-%m-%d")
            day = daily_map.get(
                d,
                {
                    "totalRequests": 0,
                    "fastModelRequests": 0,
                    "advancedModelRequests": 0,
                    "tokensUsed": 0,
                    "estimatedCost": 0.0,
                    "latencySum": 0,
                },
            )
            count = day["totalRequests"] or 1
            daily_metrics.append(
                {
                    "date": d,
                    "totalRequests": day["totalRequests"],
                    "fastModelRequests": day["fastModelRequests"],
                    "advancedModelRequests": day["advancedModelRequests"],
                    "tokensUsed": day["tokensUsed"],
                    "estimatedCost": round(day["estimatedCost"], 6),
                    "avgLatencyMs": round(day["latencySum"] / count, 2),
                }
            )
        daily_metrics.sort(key=lambda x: x["date"], reverse=True)

        routing_log = []
        recent_queries = (
            await queries_col.find()
            .sort("createdAt", -1)
            .limit(50)
            .to_list(50)
        )
        for q in recent_queries:
            routing = q.get("modelRouting", {})
            tier = routing.get("modelTier", "fast")
            tokens = q.get("tokensUsed", 0)
            routing_log.append(
                {
                    "id": q.get("queryId", str(q.get("_id", ""))),
                    "queryPreview": (q.get("query", ""))[:100],
                    "selectedModel": routing.get("selectedModel", ""),
                    "modelTier": tier,
                    "routingReason": routing.get("routingReason", ""),
                    "tokensUsed": tokens,
                    "latencyMs": q.get("latencyMs", 0),
                    "estimatedCost": round(calculate_cost(tier, tokens), 6),
                    "timestamp": to_iso(q.get("createdAt")),
                }
            )

        return {
            "totalRequests": total,
            "fastModelPct": round(fast_pct, 2),
            "totalCostSaved": round(total_saved, 4),
            "avgLatencyMs": round(avg_latency, 2),
            "dailyMetrics": daily_metrics,
            "routingLog": routing_log,
        }
    except Exception as e:
        logger.warning("get_summary failed: %s", e)
        return _mock_summary()


async def get_routing_log(limit: int = 20, skip: int = 0) -> dict:
    try:
        total = await queries_col.count_documents({})
        docs = (
            await queries_col.find()
            .sort("createdAt", -1)
            .skip(skip)
            .limit(limit)
            .to_list(limit)
        )
        entries = []
        for q in docs:
            routing = q.get("modelRouting", {})
            tier = routing.get("modelTier", "fast")
            tokens = q.get("tokensUsed", 0)
            entries.append(
                {
                    "id": q.get("queryId", str(q.get("_id", ""))),
                    "queryPreview": (q.get("query", ""))[:100],
                    "selectedModel": routing.get("selectedModel", ""),
                    "modelTier": tier,
                    "routingReason": routing.get("routingReason", ""),
                    "tokensUsed": tokens,
                    "latencyMs": q.get("latencyMs", 0),
                    "estimatedCost": round(calculate_cost(tier, tokens), 6),
                    "timestamp": to_iso(q.get("createdAt")),
                }
            )
        return {"entries": entries, "total": total, "limit": limit, "skip": skip}
    except Exception as e:
        logger.warning("get_routing_log failed: %s", e)
        return {"entries": [], "total": 0, "limit": limit, "skip": skip}
