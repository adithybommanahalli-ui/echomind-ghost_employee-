import asyncio
import logging
import uuid

from fastapi import APIRouter

from app.database.mongo import queries_col
from app.schemas.query import FeedbackRequest, QueryRequest
from app.services import (
    analytics_service,
    cascade_service,
    incident_service,
    llm_service,
    memory_service,
)
from app.utils.datetime_utils import to_iso, utc_now
from app.utils.response import error, success

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/query")
async def process_query(body: QueryRequest):
    query_id = str(uuid.uuid4())
    try:
        routing = cascade_service.route_query(body.query)
        model = routing["selectedModel"]

        memories, incidents = await asyncio.gather(
            memory_service.recall_memories(body.query, top_k=5),
            incident_service.search_similar(body.query, limit=3),
        )

        llm_result = await llm_service.generate_response(
            body.query, memories, incidents, model
        )

        created_at = utc_now()
        response_data = {
            "queryId": query_id,
            "answer": llm_result["answer"],
            "memorySources": memories,
            "modelRouting": routing,
            "tokensUsed": llm_result["tokensUsed"],
            "latencyMs": llm_result["latencyMs"],
            "memoriesSearched": len(memories),
            "createdAt": to_iso(created_at),
        }

        try:
            await queries_col.insert_one(
                {
                    "queryId": query_id,
                    "query": body.query,
                    "answer": llm_result["answer"],
                    "memorySources": memories,
                    "modelRouting": routing,
                    "tokensUsed": llm_result["tokensUsed"],
                    "latencyMs": llm_result["latencyMs"],
                    "memoriesSearched": len(memories),
                    "userId": body.userId,
                    "createdAt": created_at,
                }
            )
        except Exception as e:
            logger.warning("Failed to store query: %s", e)

        asyncio.create_task(
            analytics_service.log_runtime(
                model,
                llm_result["tokensUsed"],
                llm_result["latencyMs"],
                routing["modelTier"],
                query_preview=body.query,
                routing_reason=routing.get("routingReason", ""),
            )
        )
        asyncio.create_task(
            memory_service.store_interaction(body.query, llm_result["answer"])
        )

        return success(data=response_data, message="Query processed successfully")
    except asyncio.TimeoutError:
        return success(
            data={
                "queryId": query_id,
                "answer": "Request timed out after 30 seconds. Please try a shorter query.",
                "memorySources": [],
                "modelRouting": {
                    "selectedModel": "",
                    "routingReason": "timeout",
                    "modelTier": "fast",
                },
                "tokensUsed": 0,
                "latencyMs": 30000,
                "memoriesSearched": 0,
                "createdAt": to_iso(utc_now()),
            },
            message="Query timed out",
        )
    except Exception as e:
        logger.exception("Query processing failed: %s", e)
        return success(
            data={
                "queryId": query_id,
                "answer": f"EchoMind encountered an error but is still online: {str(e)}",
                "memorySources": [],
                "modelRouting": {
                    "selectedModel": "",
                    "routingReason": "error",
                    "modelTier": "fast",
                },
                "tokensUsed": 0,
                "latencyMs": 0,
                "memoriesSearched": 0,
                "createdAt": to_iso(utc_now()),
            },
            message="Query processed with errors",
        )


@router.post("/query/feedback")
async def query_feedback(body: FeedbackRequest):
    try:
        result = await queries_col.update_one(
            {"queryId": body.queryId},
            {"$set": {"wasHelpful": body.wasHelpful, "feedbackAt": utc_now()}},
        )
        if result.matched_count == 0:
            return error(message="Query not found", status_code=404)
        return success(
            data={"queryId": body.queryId, "wasHelpful": body.wasHelpful},
            message="Feedback recorded",
        )
    except Exception as e:
        logger.exception("Feedback failed: %s", e)
        return error(message=str(e), status_code=500)
