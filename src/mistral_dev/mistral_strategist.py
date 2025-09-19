import httpx, json
from typing import Dict
from tenacity import retry, wait_random_exponential, stop_after_attempt
from .schemas import Task, Plan
from .config import settings

PLAN_PROMPT = """You are Mistral Strategist. Return JSON with keys steps, risks, test_plan.
Limit to 4-8 steps. Be concrete and atomic."""

@retry(wait=wait_random_exponential(min=1, max=10), stop=stop_after_attempt(3))
def draft_plan(task: Task) -> Plan:
    # NOTE: Replace with real Mistral API; provisional heuristic output to unblock flow.
    # Keep offline-safe by fabricating a minimal plan when no API key.
    if not settings.MISTRAL_API_KEY or settings.MISTRAL_API_KEY == "replace_me":
        return Plan(task_id=task.id,
                   steps=["Identify files", "Draft minimal change", "Write test", "Run pytest"],
                   risks=["ambiguous acceptance", "large diff"],
                   test_plan=["pytest -q"])

    headers = {"Authorization": f"Bearer {settings.MISTRAL_API_KEY}"}
    payload = {
        "model": settings.MISTRAL_MODEL,
        "messages": [
            {"role":"system","content":PLAN_PROMPT},
            {"role":"user","content":json.dumps(task.model_dump())}
        ],
        "max_tokens": settings.MAX_TOKENS,
    }
    # Placeholder safe path: return local plan even without network
    return Plan(task_id=task.id,
               steps=["Identify files", "Draft change", "Write test", "Run pytest"],
               risks=["token overflow","non-idempotent patch"],
               test_plan=["pytest -q"])
