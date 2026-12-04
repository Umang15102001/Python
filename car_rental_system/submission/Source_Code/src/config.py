"""Central configuration constants and runtime path resolution."""

from __future__ import annotations

import os
import sys
from pathlib import Path

APP_NAME: str = "DriveSmart Pro — Car Rental System"
APP_VERSION: str = "1.0.0"
SCHEMA_VERSION: int = 1


def get_app_data_dir() -> Path:
    """Return a writable directory for persistent SQLite storage.

    When packaged as a frozen executable (e.g., PyInstaller), store data in a
    dedicated user-writable directory so the database persists across runs even
    if the app bundle resides in a read-only location.
    """
    if getattr(sys, "frozen", False):
        base = Path(os.path.expanduser("~")) / ".drivesmart_car_rental"
    else:
        base = Path(__file__).resolve().parent.parent / "data"
    base.mkdir(parents=True, exist_ok=True)
    return base


DEFAULT_DB_PATH: Path = get_app_data_dir() / "car_rental.db"

# Fee calculation & business rule constants
ADD_ON_DAILY_RATES: dict[str, float] = {
    "Full Insurance": 25.0,
    "GPS Navigation": 10.0,
    "Child Safety Seat": 12.0,
    "Roadside Assistance Plus": 8.0,
}

WEEKEND_SURGE_MULTIPLIER: float = 1.15  # 15% surge on Fri/Sat/Sun days
LONG_TERM_DISCOUNT_DAYS: int = 7
LONG_TERM_DISCOUNT_RATE: float = 0.10  # 10% discount on base rental for 7+ days
LOYALTY_DISCOUNT_THRESHOLD: int = 100
LOYALTY_DISCOUNT_RATE: float = 0.05  # Additional 5% discount for loyal customers
TAX_RATE: float = 0.15  # 15% GST
DEFAULT_SERVICE_INTERVAL_KM: int = 10000
MAINTENANCE_WARNING_BUFFER_KM: int = 500
PBKDF2_ITERATIONS: int = 120_000
