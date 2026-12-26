"""One small client for any OpenAI-compatible provider. Tracks tokens and real cost."""
import json, threading
from dataclasses import dataclass
from functools import lru_cache
from openai import OpenAI
from .config import settings

class BudgetExceeded(RuntimeError):
    pass

class NoReply(RuntimeError):
    """The provider declined the request or the reply was cut off."""

@dataclass
class Usage:
    calls: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    cost_usd: float = 0.0
    def add(self, other):
        for f in self.__dataclass_fields__:
            setattr(self, f, getattr(self, f) + getattr(other, f))

_lock, total = threading.Lock(), Usage()

@lru_cache
def client():
    if not settings.openrouter_api_key:
        raise RuntimeError("OPENROUTER_API_KEY is empty. Put your key in the .env file.")
    return OpenAI(base_url=settings.llm_base_url, api_key=settings.openrouter_api_key, max_retries=4, timeout=60)

def ask_json(system: str, user: str, name: str, schema: dict, temperature: float = 0.0, model: str | None = None):
    """Returns (parsed object, usage)."""
    with _lock:
        if total.cost_usd >= settings.max_run_cost_usd:
            raise BudgetExceeded(f"Stopped at ${total.cost_usd:.2f} (MAX_RUN_COST_USD).")
    r = client().chat.completions.create(
        model=model or settings.llm_model, temperature=temperature, max_tokens=8000,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        response_format={"type": "json_schema", "json_schema": {"name": name, "strict": True, "schema": schema}})
    u = r.usage
    use = Usage(1, u.prompt_tokens, u.completion_tokens, float(getattr(u, "cost", 0) or 0))
    with _lock:
        total.add(use)
    c = r.choices[0]
    if c.finish_reason != "stop" or not c.message.content:
        raise NoReply(f"{c.finish_reason}: {(getattr(c.message, 'refusal', None) or 'no content')[:160]}")
    return json.loads(c.message.content), use
