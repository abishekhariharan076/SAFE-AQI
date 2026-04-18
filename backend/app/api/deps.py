"""
FastAPI Dependencies

Common dependencies used across API routes.
"""
from typing import Generator

from app.database import db, Database


def get_db_session() -> Database:
    """
    Dependency that provides database session to routes.

    Yields:
        Database: Database connection manager instance
    """
    database = db
    try:
        yield database
    finally:
        # Cleanup if needed
        pass
