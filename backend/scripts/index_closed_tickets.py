from __future__ import annotations
import argparse
import hashlib
import sys
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.config import get_settings
from app.services.embeddings import EmbeddingService
from app.services.servicenow_client import ServiceNowClient
from app.services.vector_store import VectorStore


def source_instance() -> str:
    return urlparse(get_settings().sn_instance_url).netloc.lower()


def normalize_text(rec: dict) -> str:
    return " | ".join(
        [
            str(rec.get("short_description", "") or ""),
            str(rec.get("u_issue_description", "") or rec.get("description", "") or ""),
            str(rec.get("u_resolution_notes", "") or rec.get("u_resoluton_notes", "") or rec.get("close_notes", "") or ""),
            str(rec.get("work_notes", "") or ""),
        ]
    )


def to_metadata(table: str, rec: dict) -> dict:
    def scalar(v):
        if isinstance(v, dict):
            return str(v.get("value", "") or "")
        if isinstance(v, (list, tuple)):
            return ", ".join([str(x) for x in v])
        if v is None:
            return ""
        return str(v)

    return {
        "source_instance": source_instance(),
        "table": scalar(table),
        "sys_id": scalar(rec.get("sys_id", "")),
        "number": scalar(rec.get("number", "")),
        "short_description": scalar(rec.get("short_description", "")),
        "issue_description": scalar(rec.get("u_issue_description", "") or rec.get("description", "")),
        "resolution_notes": scalar(rec.get("u_resolution_notes", "") or rec.get("u_resoluton_notes", "") or rec.get("close_notes", "")),
        "resolution_code": scalar(rec.get("u_resolution_code", "") or rec.get("close_code", "")),
        "work_notes": scalar(rec.get("work_notes", "")),
        "category": scalar(rec.get("category", "")),
        "subcategory": scalar(rec.get("subcategory", "")),
        "channel": scalar(rec.get("type", "") or rec.get("contact_type", "")),
        "assigned_to": scalar(rec.get("assigned_to", "")),
        "status": scalar(rec.get("state", "") or rec.get("incident_state", "")),
        "close_notes": scalar(rec.get("close_notes", "")),
        "updated_on": scalar(rec.get("sys_updated_on", "")),
    }


def record_id(table: str, rec: dict) -> str:
    basis = f"{table}:{rec.get('sys_id', '')}:{rec.get('sys_updated_on', '')}"
    return hashlib.sha1(basis.encode("utf-8")).hexdigest()


def fetch_all_closed() -> list[tuple[str, dict]]:
    s = get_settings()
    client = ServiceNowClient()
    fields = ",".join(
        [
            "sys_id", "number", "short_description", "description", "u_issue_description",
            "u_resolution_notes", "u_resoluton_notes", "close_notes", "u_resolution_code", "close_code",
            "work_notes", "category", "subcategory", "type", "contact_type",
            "assigned_to", "state", "incident_state", "sys_updated_on",
        ]
    )
    out: list[tuple[str, dict]] = []
    for table in [s.sn_interaction_table, s.sn_incident_table]:
        offset = 0
        while True:
            rows = client.get_closed_records(table=table, fields=fields, limit=1000, offset=offset)
            if not rows:
                break
            out.extend([(table, r) for r in rows])
            offset += len(rows)
            if len(rows) < 1000 or offset >= s.sn_query_limit:
                break
    return out


def run_index() -> None:
    emb = EmbeddingService()
    store = VectorStore()
    records = fetch_all_closed()
    ids: list[str] = []
    vectors: list[list[float]] = []
    docs: list[str] = []
    metas: list[dict] = []

    for table, rec in records:
        doc = normalize_text(rec)
        if len(doc.strip()) < 10:
            continue
        ids.append(record_id(table, rec))
        docs.append(doc)
        metas.append(to_metadata(table, rec))
        vectors.append(emb.embed(doc))

    if ids:
        store.upsert(ids=ids, embeddings=vectors, metadatas=metas, documents=docs)
    print(f"Indexed records: {len(ids)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--full", action="store_true", help="Full indexing run")
    _ = parser.parse_args()
    run_index()
