from fastapi import APIRouter

from backend.app.api.v1 import assets, auth, findings, health, scans

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(scans.router)
api_router.include_router(assets.router)
api_router.include_router(findings.router)
