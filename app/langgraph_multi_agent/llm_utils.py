import json
import re
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage

from app.langchain_agents.factory import build_agent_model

_JSON_BLOCK_RE = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.DOTALL)


def _extract_json(text: str) -> dict[str, Any]:
    text = text.strip()
    m = _JSON_BLOCK_RE.search(text)
    if m:
        text = m.group(1)
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end != -1 and end > start:
        text = text[start : end + 1]
    return json.loads(text)


def call_llm_json(
    system_prompt: str,
    user_prompt: str,
    *,
    provider: str = "deepseek",
    model_name: str = "deepseek-chat",
    temperature: float = 0,
) -> dict[str, Any]:
    model = build_agent_model(
        provider=provider,
        model_name=model_name,
        temperature=temperature,
    )
    resp = model.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt),
    ])
    content = resp.content
    if isinstance(content, list):
        content = "".join(
            part.get("text", "") if isinstance(part, dict) else str(part)
            for part in content
        )
    return _extract_json(str(content))