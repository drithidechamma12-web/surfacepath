"""Demo against localhost with MOCK_NMAP — authorized lab use only."""

from __future__ import annotations

import time

import httpx

BASE = "http://127.0.0.1:8000/api/v1"


def main() -> None:
    with httpx.Client(timeout=30.0) as client:
        user = f"demo_{int(time.time())}"
        client.post(
            f"{BASE}/auth/register",
            json={
                "username": user,
                "email": f"{user}@example.com",
                "password": "password123",
            },
        )
        token = client.post(
            f"{BASE}/auth/login",
            json={"username": user, "password": "password123"},
        ).json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        scan = client.post(
            f"{BASE}/scans",
            headers=headers,
            json={"target": "127.0.0.1", "profile": "quick"},
        ).json()
        print("Created scan", scan["id"], "- start the worker if not running")
        for _ in range(60):
            detail = client.get(f"{BASE}/scans/{scan['id']}", headers=headers).json()
            print("status", detail["status"], "progress", detail["progress"])
            if detail["status"] in {"completed", "failed", "cancelled"}:
                break
            time.sleep(2)
        print("assets", client.get(f"{BASE}/scans/{scan['id']}/assets", headers=headers).json())
        print("findings count", len(client.get(f"{BASE}/scans/{scan['id']}/findings", headers=headers).json()))


if __name__ == "__main__":
    main()
