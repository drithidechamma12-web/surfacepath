from datetime import datetime

from pydantic import BaseModel


class ServiceOut(BaseModel):
    id: int
    asset_id: int
    port: int
    protocol: str
    service_name: str | None
    product: str | None
    version: str | None
    state: str

    model_config = {"from_attributes": True}


class AssetOut(BaseModel):
    id: int
    scan_id: int
    ip_address: str
    hostname: str | None
    mac_address: str | None
    created_at: datetime
    services: list[ServiceOut] = []

    model_config = {"from_attributes": True}
