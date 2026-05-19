import logging

from fastapi import APIRouter, Query

from app.services import analytics_service
from app.utils.response import error, success

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/analytics/summary")
async def analytics_summary():
    try:
        summary = await analytics_service.get_summary()
        return success(data=summary, message="Analytics summary retrieved")
    except Exception as e:
        logger.exception("Analytics summary failed: %s", e)
        return error(message=str(e), status_code=500)


@router.get("/analytics/routing-log")
async def routing_log(
    limit: int = Query(20, ge=1, le=100),
    skip: int = Query(0, ge=0),
):
    try:
        result = await analytics_service.get_routing_log(limit, skip)
        return success(data=result, message="Routing log retrieved")
    except Exception as e:
        logger.exception("Routing log failed: %s", e)
        return error(message=str(e), status_code=500)
