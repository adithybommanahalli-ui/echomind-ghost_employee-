"""Seed EchoMind database with demo incidents, employees, and admin user."""

import asyncio
from datetime import datetime, timezone

from app.database.mongo import employees_col, incidents_col, users_col
from app.middleware.auth_middleware import hash_password
from app.services import memory_service
from app.utils.datetime_utils import utc_now

INCIDENTS = [
    {
        "title": "API Gateway Timeout on /orders endpoint",
        "description": "Staging deployment failing with 504 errors from load balancer. All /orders requests timing out after 30 seconds.",
        "rootCause": "PostgreSQL query missing index on orders.created_at causing full table scan taking 90+ seconds",
        "resolution": "Added index: CREATE INDEX idx_orders_created_at ON orders(created_at DESC). Query time reduced from 90s to 0.3s. Nginx timeout also increased to 120s as safeguard.",
        "resolvedBy": "Rahul Sharma, Backend Team",
        "department": "Engineering",
        "severity": "critical",
        "tags": ["deployment", "postgresql", "timeout", "nginx", "index"],
    },
    {
        "title": "JWT Token Expiry Silent Failure in Auth Service",
        "description": "Users getting logged out randomly. Auth service not returning proper 401, silently failing.",
        "rootCause": "Expiry check using < instead of <= causing tokens expiring exactly at boundary to pass through incorrectly",
        "resolution": "Fixed operator in auth middleware: changed token_exp < current_time to token_exp <= current_time. Deployed hotfix.",
        "resolvedBy": "Arjun Mehta, Auth Team",
        "department": "Engineering",
        "severity": "high",
        "tags": ["auth", "jwt", "security", "middleware", "hotfix"],
    },
    {
        "title": "Redis Cache Stampede During Flash Sale Event",
        "description": "Production API latency spiked to 8000ms during flash sale. Redis overwhelmed. Database connections maxed out.",
        "rootCause": "All cache keys expired simultaneously under load. Thundering herd problem. No cache lock mechanism.",
        "resolution": "Implemented probabilistic early expiry: cache TTL = base_ttl * (0.9 + random * 0.2). Added Redis lock with 500ms timeout for cache miss reconstruction.",
        "resolvedBy": "Priya Nair, Database Team",
        "department": "Engineering",
        "severity": "critical",
        "tags": ["redis", "cache", "performance", "flash-sale", "database"],
    },
    {
        "title": "Memory Leak in Node.js Background Worker",
        "description": "Worker process memory growing 50MB/hour. OOM kill every 6 hours. Jobs being lost on restart.",
        "rootCause": "EventEmitter listeners added inside job processor loop without cleanup. Each job added listener, none removed.",
        "resolution": "Added emitter.removeAllListeners() in job completion callback. Added process.on('exit') cleanup handler. Memory stable at 120MB.",
        "resolvedBy": "Sarah Kim, Platform Team",
        "department": "Engineering",
        "severity": "medium",
        "tags": ["nodejs", "memory-leak", "worker", "eventemitter", "background-jobs"],
    },
    {
        "title": "S3 CORS Policy Blocking CDN Image Uploads",
        "description": "Frontend image uploads failing in production. CORS error on S3 presigned URL requests from CDN domain.",
        "rootCause": "S3 bucket CORS policy whitelisted app domain but not CDN subdomain added 2 weeks prior.",
        "resolution": "Updated S3 CORS configuration to include cdn.company.com. Added wildcard *.company.com to future-proof. Changes propagated in 15 minutes.",
        "resolvedBy": "Rahul Sharma, Backend Team",
        "department": "Engineering",
        "severity": "medium",
        "tags": ["s3", "cors", "cdn", "infrastructure", "uploads"],
    },
    {
        "title": "PostgreSQL Connection Pool Exhaustion Under Load",
        "description": "API returning 500 errors under 200 concurrent users. Logs showing: remaining connection slots reserved.",
        "rootCause": "Connection pool max_connections set to 20. Each API instance using up to 25 connections. 3 instances = 75 connections exceeding Postgres limit of 100.",
        "resolution": "Implemented PgBouncer connection pooler. Reduced per-instance pool to 10. Added connection wait timeout with retry. Supports 500+ concurrent users now.",
        "resolvedBy": "Priya Nair, Database Team",
        "department": "Engineering",
        "severity": "high",
        "tags": ["postgresql", "connection-pool", "scaling", "pgbouncer", "performance"],
    },
    {
        "title": "Billing Service Webhook Signature Validation Failure",
        "description": "Stripe webhooks returning 400. Subscription updates not processing. Customers not getting access after payment.",
        "rootCause": "Webhook secret rotated in Stripe dashboard but env variable not updated in production. Signature mismatch on all events.",
        "resolution": "Updated STRIPE_WEBHOOK_SECRET in production env. Reprocessed failed webhooks from Stripe dashboard event log. Added secret rotation runbook.",
        "resolvedBy": "Arjun Mehta, Auth Team",
        "department": "Engineering",
        "severity": "critical",
        "tags": ["billing", "stripe", "webhook", "environment", "payments"],
    },
    {
        "title": "Docker Build Cache Causing Stale Dependencies in CI",
        "description": "New npm package added by developer not available in deployed container. Works locally, fails in production.",
        "rootCause": "Docker layer cache serving old node_modules layer. COPY package.json and npm install steps cached even after package.json changed.",
        "resolution": "Added --no-cache flag to CI build. Restructured Dockerfile to COPY package*.json before COPY . to properly invalidate cache on dependency changes.",
        "resolvedBy": "Sarah Kim, Platform Team",
        "department": "Engineering",
        "severity": "medium",
        "tags": ["docker", "ci-cd", "npm", "cache", "deployment"],
    },
]

EMPLOYEES = [
    {
        "name": "Rahul Sharma",
        "role": "Senior Backend Engineer",
        "team": "Backend",
        "department": "Engineering",
        "expertiseTags": ["PostgreSQL", "Nginx", "API Design", "S3", "Performance"],
        "incidentsResolved": 34,
        "knowledgeScore": 94.0,
        "status": "alumni",
        "departedAt": datetime(2024, 1, 15, tzinfo=timezone.utc),
        "knowledgePreservedAt": datetime(2024, 1, 15, tzinfo=timezone.utc),
        "lastActive": datetime(2024, 1, 10, tzinfo=timezone.utc),
    },
    {
        "name": "Priya Nair",
        "role": "Database Engineer",
        "team": "Database",
        "department": "Engineering",
        "expertiseTags": ["PostgreSQL", "Redis", "Query Optimization", "PgBouncer"],
        "incidentsResolved": 28,
        "knowledgeScore": 89.0,
        "status": "active",
        "lastActive": utc_now(),
    },
    {
        "name": "Arjun Mehta",
        "role": "Auth Systems Lead",
        "team": "Auth",
        "department": "Engineering",
        "expertiseTags": ["JWT", "OAuth", "Security", "Stripe", "Middleware"],
        "incidentsResolved": 19,
        "knowledgeScore": 82.0,
        "status": "active",
        "lastActive": utc_now(),
    },
    {
        "name": "Sarah Kim",
        "role": "Platform Engineer",
        "team": "Platform",
        "department": "Engineering",
        "expertiseTags": ["Node.js", "Docker", "CI/CD", "Kubernetes", "Monitoring"],
        "incidentsResolved": 15,
        "knowledgeScore": 76.0,
        "status": "active",
        "lastActive": utc_now(),
    },
    {
        "name": "David Chen",
        "role": "Infrastructure Engineer",
        "team": "Infrastructure",
        "department": "Engineering",
        "expertiseTags": ["AWS", "Terraform", "Networking", "Load Balancers"],
        "incidentsResolved": 12,
        "knowledgeScore": 71.0,
        "status": "alumni",
        "departedAt": datetime(2024, 3, 1, tzinfo=timezone.utc),
        "knowledgePreservedAt": datetime(2024, 3, 1, tzinfo=timezone.utc),
        "lastActive": datetime(2024, 2, 28, tzinfo=timezone.utc),
    },
]


async def seed():
    incident_count = 0
    memory_count = 0

    existing_incidents = await incidents_col.count_documents({})
    if existing_incidents == 0:
        now = utc_now()
        for inc in INCIDENTS:
            doc = {
                **inc,
                "aiConfidence": 0.85,
                "createdAt": now,
                "updatedAt": now,
            }
            result = await incidents_col.insert_one(doc)
            doc["id"] = str(result.inserted_id)
            doc["_id"] = result.inserted_id
            await memory_service.store_incident(doc)
            incident_count += 1
            memory_count += 1
    else:
        incident_count = existing_incidents
        from app.database.mongo import memory_logs_col

        memory_count = await memory_logs_col.count_documents({})

    employee_count = await employees_col.count_documents({})
    if employee_count == 0:
        await employees_col.insert_many(EMPLOYEES)
        employee_count = len(EMPLOYEES)

    admin = await users_col.find_one({"email": "admin@echomind.ai"})
    if not admin:
        await users_col.insert_one(
            {
                "email": "admin@echomind.ai",
                "passwordHash": hash_password("echomind2024"),
                "name": "Admin User",
                "role": "admin",
                "department": "Engineering",
            }
        )

    print(
        f"Seeded {incident_count} incidents, {employee_count} employees, {memory_count} memories"
    )


def main():
    asyncio.run(seed())


if __name__ == "__main__":
    main()
