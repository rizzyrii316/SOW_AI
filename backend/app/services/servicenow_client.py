from __future__ import annotations
from typing import Any
import requests
from app.core.config import get_settings


class ServiceNowClient:
    def __init__(self) -> None:
        s = get_settings()
        self.base = s.sn_instance_url.rstrip("/")
        self.session = requests.Session()
        self.session.auth = (s.sn_username, s.sn_password)
        self.session.headers.update({"Accept": "application/json", "Content-Type": "application/json"})

    def _raise_for_status(self, response: requests.Response, action: str) -> None:
        if response.ok:
            return
        detail = response.text[:500] if response.text else response.reason
        raise RuntimeError(f"ServiceNow {action} failed for {self.base}: {response.status_code} {detail}")

    def get_records(self, table: str, fields: str, limit: int, query: str = "", offset: int = 0) -> list[dict[str, Any]]:
        try:
            r = self.session.get(
                f"{self.base}/api/now/table/{table}",
                params={
                    "sysparm_query": query,
                    "sysparm_fields": fields,
                    "sysparm_limit": limit,
                    "sysparm_offset": offset,
                },
                timeout=30,
            )
        except requests.RequestException as exc:
            raise RuntimeError(f"ServiceNow read from {table} failed for {self.base}: {exc}") from exc
        self._raise_for_status(r, f"read from {table}")
        return r.json().get("result", [])

    def get_closed_records(self, table: str, fields: str, limit: int, offset: int = 0) -> list[dict[str, Any]]:
        q = "state=closed_complete^ORstate=closed^ORincident_state=7"
        return self.get_records(table=table, fields=fields, limit=limit, query=q, offset=offset)

    def insert_feedback(self, table: str, payload: dict[str, Any]) -> dict[str, Any]:
        try:
            r = self.session.post(f"{self.base}/api/now/table/{table}", json=payload, timeout=20)
        except requests.RequestException as exc:
            raise RuntimeError(f"ServiceNow write to {table} failed for {self.base}: {exc}") from exc
        self._raise_for_status(r, f"write to {table}")
        return r.json()
