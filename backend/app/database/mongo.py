from motor.motor_asyncio import AsyncIOMotorClient
from app.config.settings import settings

client = AsyncIOMotorClient(settings.MONGODB_URL)
db = client[settings.MONGODB_DB]

incidents_col = db["incidents"]
employees_col = db["employees"]
users_col = db["users"]
queries_col = db["ai_queries"]
analytics_col = db["runtime_analytics"]
memory_logs_col = db["memory_logs"]
settings_col = db["settings"]


async def create_indexes():
    await incidents_col.create_index(
        [("title", "text"), ("description", "text"), ("tags", "text")]
    )
    await incidents_col.create_index([("severity", 1)])
    await incidents_col.create_index([("department", 1)])
    await incidents_col.create_index([("createdAt", -1)])
    await queries_col.create_index([("createdAt", -1)])
    await analytics_col.create_index([("timestamp", -1)])
    await users_col.create_index([("email", 1)], unique=True)
    await memory_logs_col.create_index([("timestamp", -1)])
