import logging

from fastapi import APIRouter, Query

from app.schemas.incident import IncidentCreate
from app.services import incident_service
from app.utils.response import error, success

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/incidents/timeline")
async def incidents_timeline():
    try:
        timeline = await incident_service.get_timeline()
        return success(data={"timeline": timeline}, message="Incident timeline retrieved")
    except Exception as e:
        logger.exception("Timeline failed: %s", e)
        return error(message=str(e), status_code=500)


@router.get("/incidents")
async def list_incidents(
    severity: str | None = None,
    department: str | None = None,
    tag: str | None = None,
    search: str | None = None,
    limit: int = Query(20, ge=1, le=100),
    skip: int = Query(0, ge=0),
):
    try:
        filters = {
            "severity": severity,
            "department": department,
            "tag": tag,
            "search": search,
        }
        result = await incident_service.get_incidents(filters, limit, skip)
        return success(data=result, message="Incidents retrieved")
    except Exception as e:
        logger.exception("List incidents failed: %s", e)
        return error(message=str(e), status_code=500)


@router.get("/incidents/{incident_id}")
async def get_incident(incident_id: str):
    try:
        incident = await incident_service.get_incident_by_id(incident_id)
        if not incident:
            return error(message="Incident not found", status_code=404)
        return success(data=incident, message="Incident retrieved")
    except Exception as e:
        logger.exception("Get incident failed: %s", e)
        return error(message=str(e), status_code=500)


@router.post("/incidents")
async def create_incident(body: IncidentCreate):
    try:
        incident = await incident_service.create_incident(body)
        return success(
            data=incident,
            message="Incident created",
            status_code=201,
        )
    except Exception as e:
        logger.exception("Create incident failed: %s", e)
        return error(message=str(e), status_code=500)
