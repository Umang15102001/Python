"""Singleton pattern: Thread-safe SQLite database and schema migration manager."""

from __future__ import annotations

import sqlite3
import threading
from datetime import datetime
from pathlib import Path

from src.config import DEFAULT_DB_PATH, SCHEMA_VERSION


class DatabaseManager:
    """Thread-safe Singleton managing SQLite connections, indexes, and migrations."""

    _instance: DatabaseManager | None = None
    _lock: threading.Lock = threading.Lock()

    def __new__(cls, db_path: Path | str | None = None) -> DatabaseManager:
        """Return the single instance, creating it safely on first invocation."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    instance = super().__new__(cls)
                    instance._initialized = False
                    cls._instance = instance
        return cls._instance

    def __init__(self, db_path: Path | str | None = None) -> None:
        if self._initialized:
            return
        self._db_path = Path(db_path) if db_path is not None else DEFAULT_DB_PATH
        self._conn_lock = threading.Lock()
        self._conn: sqlite3.Connection | None = None
        self._initialized = True
        self.initialize_schema()

    @classmethod
    def get_instance(cls, db_path: Path | str | None = None) -> DatabaseManager:
        """Explicit Singleton accessor returning the shared DatabaseManager."""
        return cls(db_path=db_path)

    @classmethod
    def reset_instance(cls) -> None:
        """Close connection and reset Singleton state (intended for isolated tests)."""
        with cls._lock:
            if cls._instance is not None:
                cls._instance.close()
                cls._instance = None

    @property
    def db_path(self) -> Path:
        """Return the configured SQLite file path."""
        return self._db_path

    def get_connection(self) -> sqlite3.Connection:
        """Return an active SQLite connection configured with row factory and FK checks."""
        with self._conn_lock:
            if self._conn is None:
                if str(self._db_path) != ":memory:":
                    self._db_path.parent.mkdir(parents=True, exist_ok=True)
                self._conn = sqlite3.connect(str(self._db_path), check_same_thread=False)
                self._conn.row_factory = sqlite3.Row
                self._conn.execute("PRAGMA foreign_keys = ON;")
                # WAL improves concurrent read responsiveness for non-memory DBs
                if str(self._db_path) != ":memory:":
                    self._conn.execute("PRAGMA journal_mode = WAL;")
            return self._conn

    def close(self) -> None:
        """Close the underlying database connection cleanly."""
        with self._conn_lock:
            if self._conn is not None:
                self._conn.close()
                self._conn = None

    def initialize_schema(self) -> None:
        """Create tables, performance indexes, and record initial schema migration."""
        conn = self.get_connection()
        with conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS schema_migrations (
                    version INTEGER PRIMARY KEY,
                    applied_at TEXT NOT NULL,
                    description TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    email TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    salt TEXT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('customer', 'admin')),
                    full_name TEXT NOT NULL DEFAULT '',
                    driver_license TEXT NOT NULL DEFAULT '',
                    phone TEXT NOT NULL DEFAULT '',
                    loyalty_points INTEGER NOT NULL DEFAULT 0,
                    staff_id TEXT NOT NULL DEFAULT '',
                    department TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS cars (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    make TEXT NOT NULL,
                    model TEXT NOT NULL,
                    year INTEGER NOT NULL,
                    mileage INTEGER NOT NULL DEFAULT 0,
                    available_now INTEGER NOT NULL DEFAULT 1,
                    min_rent_period INTEGER NOT NULL DEFAULT 1,
                    max_rent_period INTEGER NOT NULL DEFAULT 30,
                    daily_rate REAL NOT NULL,
                    category TEXT NOT NULL DEFAULT 'Sedan',
                    fuel_type TEXT NOT NULL DEFAULT 'Petrol',
                    eco_score INTEGER NOT NULL DEFAULT 75,
                    last_service_mileage INTEGER NOT NULL DEFAULT 0,
                    service_interval_km INTEGER NOT NULL DEFAULT 10000,
                    needs_maintenance INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS bookings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_id INTEGER NOT NULL,
                    car_id INTEGER NOT NULL,
                    start_date TEXT NOT NULL,
                    end_date TEXT NOT NULL,
                    driver_license_snapshot TEXT NOT NULL,
                    pickup_notes TEXT NOT NULL DEFAULT '',
                    add_ons_json TEXT NOT NULL DEFAULT '[]',
                    duration_days INTEGER NOT NULL DEFAULT 1,
                    base_fee REAL NOT NULL DEFAULT 0.0,
                    dynamic_adjustment REAL NOT NULL DEFAULT 0.0,
                    add_on_fee REAL NOT NULL DEFAULT 0.0,
                    discount_amount REAL NOT NULL DEFAULT 0.0,
                    tax_amount REAL NOT NULL DEFAULT 0.0,
                    total_fee REAL NOT NULL DEFAULT 0.0,
                    fee_notes_json TEXT NOT NULL DEFAULT '[]',
                    status TEXT NOT NULL DEFAULT 'PENDING'
                        CHECK(status IN (
                            'PENDING', 'APPROVED', 'REJECTED', 'CANCELLED', 'COMPLETED'
                        )),
                    admin_comment TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY(customer_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY(car_id) REFERENCES cars(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS notifications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    message TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    is_read INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS waitlist (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_id INTEGER NOT NULL,
                    car_id INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    UNIQUE(customer_id, car_id),
                    FOREIGN KEY(customer_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY(car_id) REFERENCES cars(id) ON DELETE CASCADE
                );

                -- Indexes for high-frequency car search and date-overlap lookups
                CREATE INDEX IF NOT EXISTS idx_cars_availability
                    ON cars(available_now, needs_maintenance, category);
                CREATE INDEX IF NOT EXISTS idx_bookings_car_dates
                    ON bookings(car_id, status, start_date, end_date);
                CREATE INDEX IF NOT EXISTS idx_bookings_customer
                    ON bookings(customer_id, status);
                CREATE INDEX IF NOT EXISTS idx_notifications_user
                    ON notifications(user_id, is_read);
                """
            )
            existing = conn.execute(
                "SELECT version FROM schema_migrations WHERE version = ?",
                (SCHEMA_VERSION,),
            ).fetchone()
            if existing is None:
                conn.execute(
                    """
                    INSERT INTO schema_migrations (version, applied_at, description)
                    VALUES (?, ?, ?)
                    """,
                    (
                        SCHEMA_VERSION,
                        datetime.now().isoformat(timespec="seconds"),
                        "Initial Car Rental System schema (telemetry, notifications, waitlist)",
                    ),
                )
