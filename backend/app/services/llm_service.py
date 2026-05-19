import asyncio
import logging
import time

from groq import Groq

from app.config.settings import settings

logger = logging.getLogger(__name__)

client = Groq(api_key=settings.GROQ_API_KEY or "dummy")

SYSTEM_PROMPT = """You are EchoMind, an AI organizational memory system.
Your purpose is to help employees solve operational problems by recalling
historical incidents, previous solutions, and organizational knowledge.
When you have relevant memory, cite it specifically: mention who resolved it,
when, and what the fix was. Structure responses as:
1. Direct answer
2. Historical context (if available)
3. Step-by-step resolution
4. Prevention recommendation"""


def _format_memories(memories: list) -> str:
    if not memories:
        return "No direct memory matches found."
    return "\n".join(
        [
            f"- {m.get('title', 'Unknown')} (resolved by {m.get('resolvedBy', 'Unknown')}, "
            f"confidence: {m.get('confidenceScore', 0):.0%}): {m.get('matchReason', '')}"
            for m in memories
        ]
    )


def _format_incidents(incidents: list) -> str:
    if not incidents:
        return "No similar incidents found."
    lines = []
    for i in incidents:
        resolution = i.get("resolution", "")[:100]
        lines.append(
            f"- [{i.get('severity', 'unknown').upper()}] {i.get('title', '')}: "
            f"{i.get('rootCause', '')} → {resolution}"
        )
    return "\n".join(lines)


def _call_groq(model: str, messages: list) -> dict:
    start = time.time()
    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            max_tokens=1000,
            temperature=0.3,
            timeout=30.0,
        )
        latency_ms = int((time.time() - start) * 1000)
        answer = response.choices[0].message.content or ""
        tokens_used = response.usage.total_tokens if response.usage else 0
        return {"answer": answer, "tokensUsed": tokens_used, "latencyMs": latency_ms}
    except Exception as e:
        latency_ms = int((time.time() - start) * 1000)
        logger.warning("Groq API error: %s", e)
        return {
            "answer": (
                f"EchoMind memory system encountered an issue: {str(e)}. "
                "Please try again or check your GROQ_API_KEY."
            ),
            "tokensUsed": 0,
            "latencyMs": latency_ms,
        }


async def generate_response(
    query: str, memories: list, incidents: list, model: str
) -> dict:
    memory_context = _format_memories(memories)
    incident_context = _format_incidents(incidents)

    user_prompt = f"""Employee Query: {query}

Organizational Memory Recall:
{memory_context}

Similar Historical Incidents:
{incident_context}

Provide contextual operational guidance based on this organizational memory."""

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]

    return await asyncio.wait_for(
        asyncio.to_thread(_call_groq, model, messages),
        timeout=30.0,
    )
