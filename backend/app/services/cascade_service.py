import logging

from app.config.settings import settings

logger = logging.getLogger(__name__)

COMPLEX_KEYWORDS = [
    "timeout",
    "error",
    "failed",
    "crash",
    "down",
    "debug",
    "incident",
    "broken",
    "not working",
    "exception",
    "deploy",
    "production",
    "outage",
    "failure",
    "bug",
    "issue",
    "critical",
]

SIMPLE_KEYWORDS = ["what is", "explain", "how do", "list", "define", "when"]

_cascadeflow_available = False
try:
    import cascadeflow  # noqa: F401

    _cascadeflow_available = True
except ImportError:
    logger.debug("cascadeflow not installed; using keyword routing")


def route_query(query: str) -> dict:
    """Route query to fast or advanced model based on complexity."""
    if _cascadeflow_available:
        try:
            from cascadeflow import route  # type: ignore

            result = route(query, threshold=settings.CASCADE_COMPLEXITY_THRESHOLD)
            if isinstance(result, dict) and "selectedModel" in result:
                return result
        except Exception as e:
            logger.warning("cascadeflow routing failed: %s", e)

    q = query.lower()
    is_complex = any(k in q for k in COMPLEX_KEYWORDS)
    is_simple = any(k in q for k in SIMPLE_KEYWORDS) and not is_complex

    if is_complex:
        return {
            "selectedModel": settings.GROQ_SMART_MODEL,
            "modelTier": "advanced",
            "routingReason": "complex_incident_detected",
        }
    if is_simple:
        return {
            "selectedModel": settings.GROQ_FAST_MODEL,
            "modelTier": "fast",
            "routingReason": "simple_query",
        }
    return {
        "selectedModel": settings.GROQ_FAST_MODEL,
        "modelTier": "fast",
        "routingReason": "simple_query",
    }
