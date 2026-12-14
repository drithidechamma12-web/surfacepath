# Data model

## Entities

- **User** — username, email, hashed_password, is_active
- **Scan** — user_id, target, profile, status, progress, error_message, graph_json, timestamps
- **Asset** — scan_id, ip_address, hostname, mac_address (unique per scan+ip)
- **Service** — asset_id, port, protocol, service_name, product, version, state
- **Finding** — asset_id, optional service_id, title, description, severity, evidence, confidence, recommendation, source, cve_id, references_json
- **CveCache** — query_key, response_json, fetched_at

## Relationships

```text
User 1—* Scan 1—* Asset 1—* Service
                 Asset 1—* Finding
                 Service 0—* Finding
```

## Scan status values

`pending` → `running` → `completed` | `failed` | `cancelled`
