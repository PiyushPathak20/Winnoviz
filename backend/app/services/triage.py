import json
import logging
import re
import httpx
from pydantic import ValidationError
from ..config import settings
from ..schemas import TriageResult

logger = logging.getLogger(__name__)

FALLBACK = TriageResult(
    category="Needs Manual Review",
    urgency="Medium",
    summary="Automatic classification was unavailable. Please review this inquiry manually.",
    suggested_reply="Thank you for contacting us. Our team will review your message and get back to you."
)

ALLOWED_CATEGORIES = {"Sales", "Support", "Appointment", "Billing", "Spam", "Needs Manual Review"}
ALLOWED_URGENCIES = {"Low", "Medium", "High"}

def _extract_json(text: str) -> dict:
    text = text.strip()
    # Handle APIs that wrap JSON in markdown fences.
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("No JSON object found in model response")
    return json.loads(text[start:end + 1])

async def classify_inquiry(message: str) -> TriageResult:
    if settings.llm_force_fallback or not settings.gemini_api_key:
        logger.warning("LLM fallback used: API key missing or fallback forced")
        return FALLBACK

    prompt = f'''You are a customer support triage assistant.
Classify the customer message. Return ONLY one valid JSON object with exactly these keys:
category, urgency, summary, suggested_reply.
category must be exactly one of: Sales, Support, Appointment, Billing, Spam, Needs Manual Review.
urgency must be exactly one of: Low, Medium, High.
All values must be strings. Do not include markdown or extra text.
Customer message:
{message}
'''
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.gemini_model}:generateContent"
    headers = {
        "x-goog-api-key": settings.gemini_api_key,
        "Content-Type": "application/json",
    }
    try:
        async with httpx.AsyncClient(timeout=settings.llm_timeout_seconds) as client:
            response = await client.post(
                url,
                headers=headers,
                json={
                    "contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {
                        "temperature": 0.2,
                        "responseMimeType": "application/json",
                    },
                },
            )
            response.raise_for_status()
            payload = response.json()
            text = payload["candidates"][0]["content"]["parts"][0]["text"]
            data = _extract_json(text)
            result = TriageResult.model_validate(data)
            if result.category not in ALLOWED_CATEGORIES or result.urgency not in ALLOWED_URGENCIES:
                raise ValueError("Model returned an unsupported category or urgency")
            return result
    except (httpx.HTTPError, KeyError, IndexError, ValueError, ValidationError, json.JSONDecodeError) as exc:
        logger.exception("LLM triage failed; saving inquiry with fallback: %s", exc)
        return FALLBACK
    except Exception as exc:
        # Defensive final guard: an LLM problem must never prevent inquiry storage.
        logger.exception("Unexpected triage error; using fallback: %s", exc)
        return FALLBACK