from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from typing import Any

import httpx
from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.models import CveCache

_LAST_CALL = 0.0


def _rate_limit() -> None:
    global _LAST_CALL
    settings = get_settings()
    # Without API key NVD asks ~6s between requests; with key be gentler still.
    min_gap = 1.0 if settings.nvd_api_key else 6.5
    elapsed = time.monotonic() - _LAST_CALL
    if elapsed < min_gap:
        time.sleep(min_gap - elapsed)
    _LAST_CALL = time.monotonic()


def lookup_cves(
    db: Session, product: str | None, version: str | None, limit: int = 3
) -> list[dict[str, Any]]:
    if not product:
        return []
    key = f"{product.lower()}|{version or ''}"
    cached = db.query(CveCache).filter(CveCache.query_key == key).first()
    if cached:
        try:
            data = json.loads(cached.response_json)
            return data[:limit]
        except json.JSONDecodeError:
            pass

    settings = get_settings()
    headers = {}
    if settings.nvd_api_key:
        headers["apiKey"] = settings.nvd_api_key

    keyword = f"{product} {version}".strip()
    params = {"keywordSearch": keyword, "resultsPerPage": limit}
    results: list[dict[str, Any]] = []
    try:
        _rate_limit()
        with httpx.Client(timeout=20.0) as client:
            resp = client.get(
                "https://services.nvd.nist.gov/rest/json/cves/2.0",
                params=params,
                headers=headers,
            )
            if resp.status_code != 200:
                return []
            payload = resp.json()
            for item in payload.get("vulnerabilities", [])[:limit]:
                cve = item.get("cve", {})
                cve_id = cve.get("id")
                descriptions = cve.get("descriptions", [])
                desc = next(
                    (d.get("value") for d in descriptions if d.get("lang") == "en"),
                    "",
                )
                results.append(
                    {
                        "cve_id": cve_id,
                        "description": desc[:500],
                        "confidence": "unverified",
                        "references": [
                            r.get("url")
                            for r in cve.get("references", [])[:3]
                            if r.get("url")
                        ],
                    }
                )
    except Exception:
        return []

    db.add(
        CveCache(
            query_key=key,
            response_json=json.dumps(results),
            fetched_at=datetime.now(timezone.utc),
        )
    )
    db.commit()
    return results
