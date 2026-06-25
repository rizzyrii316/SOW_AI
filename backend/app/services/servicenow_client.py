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

    def get_closed_records(self, table: str, fields: str, limit: int, offset: int = 0) -> list[dict[str, Any]]:
        q = "state=closed_complete^ORstate=closed^ORincident_state=7"
        r = self.session.get(
            f"{self.base}/api/now/table/{table}",
            params={
                "sysparm_query": q,
                "sysparm_fields": fields,
                "sysparm_limit": limit,
                "sysparm_offset": offset,
            },
            timeout=30,
        )
        r.raise_for_status()
        return r.json().get("result", [])

    def insert_feedback(self, table: str, payload: dict[str, Any]) -> dict[str, Any]:
        r = self.session.post(f"{self.base}/api/now/table/{table}", json=payload, timeout=20)
        r.raise_for_status()
        return r.json()
