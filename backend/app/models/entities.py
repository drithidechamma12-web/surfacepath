from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from backend.app.db.base import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    scans = relationship("Scan", back_populates="user", cascade="all, delete-orphan")


class Scan(Base):
    __tablename__ = "scans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    target = Column(String(255), nullable=False)
    profile = Column(String(20), default="quick", nullable=False)
    status = Column(String(20), default="pending", nullable=False)
    progress = Column(Integer, default=0, nullable=False)
    error_message = Column(Text, nullable=True)
    graph_json = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    user = relationship("User", back_populates="scans")
    assets = relationship("Asset", back_populates="scan", cascade="all, delete-orphan")


class Asset(Base):
    __tablename__ = "assets"
    __table_args__ = (
        UniqueConstraint("scan_id", "ip_address", name="uq_asset_scan_ip"),
    )

    id = Column(Integer, primary_key=True, index=True)
    scan_id = Column(Integer, ForeignKey("scans.id"), index=True, nullable=False)
    ip_address = Column(String(45), nullable=False)
    hostname = Column(String(255), nullable=True)
    mac_address = Column(String(17), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    scan = relationship("Scan", back_populates="assets")
    services = relationship(
        "Service", back_populates="asset", cascade="all, delete-orphan"
    )
    findings = relationship(
        "Finding", back_populates="asset", cascade="all, delete-orphan"
    )


class Service(Base):
    __tablename__ = "services"
    __table_args__ = (
        UniqueConstraint("asset_id", "port", "protocol", name="uq_service_asset_port"),
    )

    id = Column(Integer, primary_key=True, index=True)
    asset_id = Column(Integer, ForeignKey("assets.id"), index=True, nullable=False)
    port = Column(Integer, nullable=False)
    protocol = Column(String(10), nullable=False)
    service_name = Column(String(100), nullable=True)
    product = Column(String(255), nullable=True)
    version = Column(String(100), nullable=True)
    state = Column(String(20), nullable=False)

    asset = relationship("Asset", back_populates="services")
    findings = relationship("Finding", back_populates="service")


class Finding(Base):
    __tablename__ = "findings"

    id = Column(Integer, primary_key=True, index=True)
    asset_id = Column(Integer, ForeignKey("assets.id"), index=True, nullable=False)
    service_id = Column(Integer, ForeignKey("services.id"), nullable=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    severity = Column(String(20), default="info", nullable=False)
    evidence = Column(Text, nullable=True)
    confidence = Column(String(20), nullable=True)
    recommendation = Column(Text, nullable=True)
    source = Column(String(100), nullable=True)
    cve_id = Column(String(32), nullable=True)
    references_json = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    asset = relationship("Asset", back_populates="findings")
    service = relationship("Service", back_populates="findings")


class CveCache(Base):
    __tablename__ = "cve_cache"

    id = Column(Integer, primary_key=True, index=True)
    query_key = Column(String(255), unique=True, index=True, nullable=False)
    response_json = Column(Text, nullable=False)
    fetched_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
