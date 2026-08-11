from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.config import get_settings
from app.services.servicenow_client import ServiceNowClient


def main() -> None:
    settings = get_settings()
    client = ServiceNowClient()
    try:
        rows = client.get_records(
            table="sys_user",
            fields="sys_id,user_name",
            limit=1,
            query=f"user_name={settings.sn_username}",
        )
    except RuntimeError as exc:
        print(f"ServiceNow auth FAILED: {exc}")
        raise SystemExit(1) from exc
    print(f"ServiceNow auth OK: {settings.sn_instance_url} user={settings.sn_username} rows={len(rows)}")


if __name__ == "__main__":
    main()
