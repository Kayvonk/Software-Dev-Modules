"""
Module 18.05 — Database Integration
SQLAlchemy engine setup, session management, and dependency injection.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase, Session
from typing import Generator
import os

# ─── Database URL ─────────────────────────────────────────────────────────────
# In production, this comes from an environment variable.
# SQLite is used here for simplicity (no separate database server needed).
# For production: "postgresql://user:password@localhost:5432/dbname"
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./app.db")

# ─── Engine ───────────────────────────────────────────────────────────────────
# The engine is the connection to the database.
# connect_args={"check_same_thread": False} is SQLite-specific:
#   SQLite connections can only be used from the thread that created them by default.
#   FastAPI uses multiple threads, so we disable this check.
#   PostgreSQL doesn't need this.
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
    echo=False,   # Set to True to print all SQL statements (useful for debugging)
)

# ─── Session Factory ──────────────────────────────────────────────────────────
# SessionLocal is a factory — calling it creates a new Session object.
# autocommit=False: we control when transactions are committed (explicit is better).
# autoflush=False: we control when changes are sent to the database.
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
)

# ─── Base Class ───────────────────────────────────────────────────────────────
# All SQLAlchemy ORM models must inherit from this Base class.
# It keeps track of all models so Base.metadata.create_all() can create their tables.
class Base(DeclarativeBase):
    pass


# ─── Database Dependency ──────────────────────────────────────────────────────
def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency that provides a database session.

    Usage in a route:
        @app.get("/users")
        async def get_users(db: Session = Depends(get_db)):
            users = db.query(User).all()
            return users

    This generator:
    1. Creates a new database session before each request
    2. Yields it to the route handler
    3. Closes the session after the request completes (even if an exception occurred)

    Using try/finally ensures the session is always closed — preventing connection leaks.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """Create all tables defined in the models. Called at startup."""
    # Import models here to ensure they're registered with Base.metadata
    from models import User, Post  # noqa: F401
    Base.metadata.create_all(bind=engine)
