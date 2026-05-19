import logging

from fastapi import APIRouter, Query

from app.services import employee_service
from app.utils.response import error, success

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/employees/alumni")
async def list_alumni():
    try:
        result = await employee_service.get_alumni()
        return success(data=result, message="Alumni employees retrieved")
    except Exception as e:
        logger.exception("Alumni list failed: %s", e)
        return error(message=str(e), status_code=500)


@router.get("/employees")
async def list_employees(
    status: str | None = None,
    department: str | None = None,
):
    try:
        result = await employee_service.get_employees(status, department)
        return success(data=result, message="Employees retrieved")
    except Exception as e:
        logger.exception("List employees failed: %s", e)
        return error(message=str(e), status_code=500)


@router.get("/employees/{employee_id}")
async def get_employee(employee_id: str):
    try:
        result = await employee_service.get_employee_with_incidents(employee_id)
        if not result:
            return error(message="Employee not found", status_code=404)
        return success(data=result, message="Employee profile retrieved")
    except Exception as e:
        logger.exception("Get employee failed: %s", e)
        return error(message=str(e), status_code=500)
