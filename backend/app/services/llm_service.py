from __future__ import annotations
import json
import requests
from app.core.config import get_settings


PROMPT_TEMPLATE = """
You are an enterprise ITSM assistant for ServiceNow.
Use only the provided context to generate recommendations.
Return strict JSON keys:
incident_summary, historical_resolutions, recommended_steps,
suggested_resolution_notes, suggested_resolution_code, possible_assignment_group.

Current issue:
{issue}

Top similar tickets context:
{context}
"""


class LLMServiceError(RuntimeError):
    pass


class LLMService:
    def __init__(self) -> None:
        self.settings = get_settings()

    def _mock(self, issue: str, context: list[dict]) -> dict:
        resolutions = [c.get("resolution_notes", "") for c in context if c.get("resolution_notes")]
        code = context[0].get("resolution_code", "Software Issue") if context else "Software Issue"
        assignment_group = "CSM_TEAM_GCC_IT_Hub_Support_Guru"
        if context and context[0].get("assigned_to"):
            assignment_group = context[0].get("assigned_to")

        # Derive steps from historical text instead of fixed generic output.
        steps: list[str] = []
        seen = set()
        for c in context[:5]:
            issue_text = (c.get("issue_description") or "").strip()
            res_text = (c.get("resolution_notes") or "").strip()
            num = (c.get("number") or "").strip()
            if issue_text:
                s = f"Review {num} symptom pattern: {issue_text[:120]}"
                if s not in seen:
                    steps.append(s)
                    seen.add(s)
            if res_text:
                s = f"Apply historical fix from {num}: {res_text[:140]}"
                if s not in seen:
                    steps.append(s)
                    seen.add(s)
            if len(steps) >= 5:
                break
        if not steps:
            steps = [
                "No strong historical matches found yet. Capture clear repro steps.",
                "Rebuild index from closed tickets to improve recommendation quality."
            ]

        return {
            "incident_summary": issue[:180],
            "historical_resolutions": resolutions[:3],
            "recommended_steps": steps,
            "suggested_resolution_notes": resolutions[0] if resolutions else "Issue analyzed, fix applied, user confirmed service restored.",
            "suggested_resolution_code": code,
            "possible_assignment_group": assignment_group,
        }

    def _openai(self, prompt: str) -> dict:
        s = self.settings
        if not s.openai_api_key:
            raise LLMServiceError("OPENAI_API_KEY is required when LLM_PROVIDER=openai")

        url = "https://api.openai.com/v1/chat/completions"
        headers = {"Authorization": f"Bearer {s.openai_api_key}", "Content-Type": "application/json"}
        payload = {
            "model": s.openai_model,
            "response_format": {"type": "json_object"},
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.2,
        }
        r = requests.post(url, headers=headers, json=payload, timeout=25)
        if not r.ok:
            raise LLMServiceError(f"OpenAI request failed: {r.status_code} {r.text[:500]}")
        content = r.json()["choices"][0]["message"]["content"]
        try:
            return json.loads(content)
        except json.JSONDecodeError as exc:
            raise LLMServiceError(f"OpenAI returned non-JSON content: {content[:500]}") from exc

    def _ollama(self, prompt: str) -> dict:
        s = self.settings
        r = requests.post(
            f"{s.ollama_base_url}/api/generate",
            json={"model": s.ollama_model, "prompt": prompt, "stream": False, "format": "json"},
            timeout=25,
        )
        if not r.ok:
            raise LLMServiceError(f"Ollama request failed: {r.status_code} {r.text[:500]}")
        content = r.json().get("response", "")
        try:
            return json.loads(content)
        except json.JSONDecodeError as exc:
            raise LLMServiceError(f"Ollama returned non-JSON content: {content[:500]}") from exc

    def generate(self, issue: str, context: list[dict]) -> dict:
        prompt = PROMPT_TEMPLATE.format(issue=issue, context=json.dumps(context, ensure_ascii=True))
        provider = self.settings.llm_provider.lower()
        if provider == "openai" and self.settings.openai_api_key:
            return self._openai(prompt)
        if provider == "ollama":
            return self._ollama(prompt)
        if provider == "mock":
            return self._mock(issue, context)
        if provider == "openai":
            raise LLMServiceError("OPENAI_API_KEY is required when LLM_PROVIDER=openai")
        raise LLMServiceError("LLM_PROVIDER must be one of: openai, ollama, mock")
