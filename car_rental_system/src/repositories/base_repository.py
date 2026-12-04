"""Abstract base repository defining shared SQLite connection access."""

from __future__ import annotations

import sqlite3

from src.patterns.db_manager import DatabaseManager


class BaseRepository:
    """Shared base class injecting the Singleton DatabaseManager."""

    def __init__(self, db_manager: DatabaseManager | None = None) -> None:
        self._db_manager = db_manager or DatabaseManager.get_instance()

    @property
    def conn(self) -> sqlite3.Connection:
        """Return the active SQLite connection."""
        return self._db_manager.get_connection()
