from sqlalchemy import create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker
from pathlib import Path
from collections.abc import Generator

DATABASE_URL = "sqlite:///" + str(
    Path(__file__).resolve().parent / "surfacepath.db"
)

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()