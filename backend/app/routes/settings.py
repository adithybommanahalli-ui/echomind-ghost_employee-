import logging

from fastapi import APIRouter

from app.config.settings import settings
from app.database.mongo import settings_col
from app.schemas.settings import SettingsUpdate
from app.utils.datetime_utils import utc_now
from app.utils.response import error, success

logger = logging.getLogger(__name__)
router = APIRouter()

DEFAULT_SETTINGS = {
    "orgName": "EchoMind",
    "fastModel": settings.GROQ_FAST_MODEL,
    "smartModel": settings.GROQ_SMART_MODEL,
    "dailyTokenBudget": settings.DAILY_TOKEN_BUDGET,
    "memoryRetentionDays": 365,
    "departments": ["Engineering", "Product", "Operations"],
}


@router.get("/settings")
async def get_settings():
    try:
        doc = await settings_col.find_one({"_id": "org"})
        if not doc:
            return success(data=DEFAULT_SETTINGS, message="Default settings returned")
        doc.pop("_id", None)
        return success(data=doc, message="Settings retrieved")
    except Exception as e:
        logger.exception("Get settings failed: %s", e)
        return error(message=str(e), status_code=500)


@router.post("/settings")
async def update_settings(body: SettingsUpdate):
    try:
        updates = {k: v for k, v in body.model_dump().items() if v is not None}
        updates["updatedAt"] = utc_now()
        await settings_col.update_one(
            {"_id": "org"},
            {"$set": updates},
            upsert=True,
        )
        doc = await settings_col.find_one({"_id": "org"})
        if doc:
            doc.pop("_id", None)
        merged = {**DEFAULT_SETTINGS, **(doc or {}), **updates}
        return success(data=merged, message="Settings updated")
    except Exception as e:
        logger.exception("Update settings failed: %s", e)
        return error(message=str(e), status_code=500)
