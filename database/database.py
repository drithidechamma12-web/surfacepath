"""Compatibility shim — prefer backend.app.db.session."""

from backend.app.db.session import SessionLocal, engine, get_db
from backend.app.db.base import Base

__all__ = ["SessionLocal", "engine", "get_db", "Base"]
