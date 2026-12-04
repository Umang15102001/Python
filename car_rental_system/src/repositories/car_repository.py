"""Car repository managing persistent fleet records and indexed queries."""

from __future__ import annotations

import sqlite3

from src.models.car import Car
from src.repositories.base_repository import BaseRepository


class CarRepository(BaseRepository):
    """SQLite CRUD and filtered query operations for Car entities."""

    @staticmethod
    def _row_to_car(row: sqlite3.Row) -> Car:
        """Hydrate a Car object from a database row."""
        return Car(
            car_id=row["id"],
            make=row["make"],
            model=row["model"],
            year=row["year"],
            mileage=row["mileage"],
            available_now=bool(row["available_now"]),
            min_rent_period=row["min_rent_period"],
            max_rent_period=row["max_rent_period"],
            daily_rate=row["daily_rate"],
            category=row["category"],
            fuel_type=row["fuel_type"],
            eco_score=row["eco_score"],
            last_service_mileage=row["last_service_mileage"],
            service_interval_km=row["service_interval_km"],
            needs_maintenance=bool(row["needs_maintenance"]),
            created_at=row["created_at"],
        )

    def create(self, car: Car) -> Car:
        """Insert a new car record into the database."""
        with self.conn:
            cursor = self.conn.execute(
                """
                INSERT INTO cars (
                    make, model, year, mileage, available_now, min_rent_period, max_rent_period,
                    daily_rate, category, fuel_type, eco_score, last_service_mileage,
                    service_interval_km, needs_maintenance, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    car.make,
                    car.model,
                    car.year,
                    car.mileage,
                    int(car.available_now),
                    car.min_rent_period,
                    car.max_rent_period,
                    car.daily_rate,
                    car.category.value,
                    car.fuel_type,
                    car.eco_score,
                    car.last_service_mileage,
                    car.service_interval_km,
                    int(car.needs_maintenance),
                    car.created_at,
                ),
            )
            car.car_id = int(cursor.lastrowid)
        return car

    def update(self, car: Car) -> Car:
        """Update an existing car record."""
        if car.car_id is None:
            raise ValueError("Cannot update a Car without a car_id.")
        with self.conn:
            self.conn.execute(
                """
                UPDATE cars SET
                    make = ?, model = ?, year = ?, mileage = ?, available_now = ?,
                    min_rent_period = ?, max_rent_period = ?, daily_rate = ?, category = ?,
                    fuel_type = ?, eco_score = ?, last_service_mileage = ?,
                    service_interval_km = ?, needs_maintenance = ?
                WHERE id = ?
                """,
                (
                    car.make,
                    car.model,
                    car.year,
                    car.mileage,
                    int(car.available_now),
                    car.min_rent_period,
                    car.max_rent_period,
                    car.daily_rate,
                    car.category.value,
                    car.fuel_type,
                    car.eco_score,
                    car.last_service_mileage,
                    car.service_interval_km,
                    int(car.needs_maintenance),
                    car.car_id,
                ),
            )
        return car

    def delete(self, car_id: int) -> bool:
        """Delete a car record by ID. Returns True if a row was removed."""
        with self.conn:
            cursor = self.conn.execute("DELETE FROM cars WHERE id = ?", (car_id,))
        return cursor.rowcount > 0

    def get_by_id(self, car_id: int) -> Car | None:
        """Retrieve a car by ID."""
        row = self.conn.execute("SELECT * FROM cars WHERE id = ?", (car_id,)).fetchone()
        return self._row_to_car(row) if row else None

    def list_all(self, only_available: bool = False) -> list[Car]:
        """List all cars or only currently bookable vehicles."""
        if only_available:
            rows = self.conn.execute(
                """
                SELECT * FROM cars
                WHERE available_now = 1 AND needs_maintenance = 0
                ORDER BY daily_rate ASC, make ASC
                """
            ).fetchall()
        else:
            rows = self.conn.execute("SELECT * FROM cars ORDER BY id ASC").fetchall()
        return [self._row_to_car(r) for r in rows]

    def search_available(
        self,
        category: str | None = None,
        max_rate: float | None = None,
        query: str | None = None,
        only_bookable: bool = True,
    ) -> list[Car]:
        """Filter vehicles dynamically using parameterized SQL conditions."""
        clauses: list[str] = []
        params: list[object] = []

        if only_bookable:
            clauses.append("available_now = 1 AND needs_maintenance = 0")
        if category and category != "All":
            clauses.append("category = ?")
            params.append(category)
        if max_rate is not None:
            clauses.append("daily_rate <= ?")
            params.append(max_rate)
        if query and query.strip():
            like = f"%{query.strip()}%"
            clauses.append("(LOWER(make) LIKE LOWER(?) OR LOWER(model) LIKE LOWER(?))")
            params.extend([like, like])

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        rows = self.conn.execute(
            f"SELECT * FROM cars {where_sql} ORDER BY eco_score DESC, daily_rate ASC",
            tuple(params),
        ).fetchall()
        return [self._row_to_car(r) for r in rows]

    def count_cars(self) -> int:
        """Return total fleet count."""
        row = self.conn.execute("SELECT COUNT(*) AS cnt FROM cars").fetchone()
        return int(row["cnt"]) if row else 0
