"""Car domain entity encapsulating fleet attributes and telemetry validation."""

from __future__ import annotations

from datetime import datetime

from src.config import DEFAULT_SERVICE_INTERVAL_KM, MAINTENANCE_WARNING_BUFFER_KM
from src.exceptions import ValidationError
from src.models.enums import CarCategory


class Car:
    """Represents a rental vehicle in the company's fleet."""

    def __init__(
        self,
        make: str,
        model: str,
        year: int,
        mileage: int,
        available_now: bool,
        min_rent_period: int,
        max_rent_period: int,
        daily_rate: float,
        category: CarCategory | str = CarCategory.SEDAN,
        fuel_type: str = "Petrol",
        eco_score: int = 75,
        last_service_mileage: int = 0,
        service_interval_km: int = DEFAULT_SERVICE_INTERVAL_KM,
        needs_maintenance: bool = False,
        car_id: int | None = None,
        created_at: str | None = None,
    ) -> None:
        self._car_id = car_id
        self.make = make
        self.model = model
        self.year = year
        self.mileage = mileage
        self._available_now = bool(available_now)
        self._min_rent_period = 1
        self._max_rent_period = 30
        self.set_rent_period_bounds(min_rent_period, max_rent_period)
        self.daily_rate = daily_rate
        self._category = (
            category if isinstance(category, CarCategory) else CarCategory(str(category))
        )
        self._fuel_type = fuel_type.strip() or "Petrol"
        self.eco_score = eco_score
        self._last_service_mileage = max(0, int(last_service_mileage))
        self._service_interval_km = max(1000, int(service_interval_km))
        self._needs_maintenance = bool(needs_maintenance) or self.is_service_due()
        self._created_at = created_at or datetime.now().isoformat(timespec="seconds")

    @property
    def car_id(self) -> int | None:
        """Return the persistent car ID."""
        return self._car_id

    @car_id.setter
    def car_id(self, value: int) -> None:
        self._car_id = value

    @property
    def make(self) -> str:
        """Return the manufacturer name."""
        return self._make

    @make.setter
    def make(self, value: str) -> None:
        cleaned = value.strip()
        if not cleaned:
            raise ValidationError("Car make cannot be empty.")
        self._make = cleaned

    @property
    def model(self) -> str:
        """Return the vehicle model name."""
        return self._model

    @model.setter
    def model(self, value: str) -> None:
        cleaned = value.strip()
        if not cleaned:
            raise ValidationError("Car model cannot be empty.")
        self._model = cleaned

    @property
    def year(self) -> int:
        """Return the manufacturing year."""
        return self._year

    @year.setter
    def year(self, value: int) -> None:
        current_year = datetime.now().year + 1
        year_int = int(value)
        if year_int < 1990 or year_int > current_year:
            raise ValidationError(f"Car year must be between 1990 and {current_year}.")
        self._year = year_int

    @property
    def mileage(self) -> int:
        """Return current odometer reading in kilometres."""
        return self._mileage

    @mileage.setter
    def mileage(self, value: int) -> None:
        km = int(value)
        if km < 0:
            raise ValidationError("Mileage cannot be negative.")
        self._mileage = km

    @property
    def available_now(self) -> bool:
        """Return whether the car is currently marked available for rent."""
        return self._available_now

    @available_now.setter
    def available_now(self, value: bool) -> None:
        self._available_now = bool(value)

    @property
    def min_rent_period(self) -> int:
        """Return minimum allowed rental duration in days."""
        return self._min_rent_period

    @property
    def max_rent_period(self) -> int:
        """Return maximum allowed rental duration in days."""
        return self._max_rent_period

    def set_rent_period_bounds(self, min_days: int, max_days: int) -> None:
        """Validate and update minimum and maximum rental periods consistently."""
        min_val = int(min_days)
        max_val = int(max_days)
        if min_val < 1:
            raise ValidationError("Minimum rent period must be at least 1 day.")
        if max_val < min_val:
            raise ValidationError("Maximum rent period must be >= minimum rent period.")
        self._min_rent_period = min_val
        self._max_rent_period = max_val

    @property
    def daily_rate(self) -> float:
        """Return standard daily rental price."""
        return self._daily_rate

    @daily_rate.setter
    def daily_rate(self, value: float) -> None:
        rate = float(value)
        if rate <= 0:
            raise ValidationError("Daily rate must be greater than zero.")
        self._daily_rate = round(rate, 2)

    @property
    def category(self) -> CarCategory:
        """Return the vehicle category."""
        return self._category

    @category.setter
    def category(self, value: CarCategory | str) -> None:
        self._category = value if isinstance(value, CarCategory) else CarCategory(str(value))

    @property
    def fuel_type(self) -> str:
        """Return fuel/powertrain type (e.g., Electric, Hybrid, Petrol)."""
        return self._fuel_type

    @fuel_type.setter
    def fuel_type(self, value: str) -> None:
        self._fuel_type = value.strip() or "Petrol"

    @property
    def eco_score(self) -> int:
        """Return sustainability rating from 1 to 100."""
        return self._eco_score

    @eco_score.setter
    def eco_score(self, value: int) -> None:
        score = int(value)
        if score < 1 or score > 100:
            raise ValidationError("Eco score must be between 1 and 100.")
        self._eco_score = score

    @property
    def last_service_mileage(self) -> int:
        """Return odometer value at last completed maintenance."""
        return self._last_service_mileage

    @last_service_mileage.setter
    def last_service_mileage(self, value: int) -> None:
        self._last_service_mileage = max(0, int(value))

    @property
    def service_interval_km(self) -> int:
        """Return kilometres allowed between scheduled services."""
        return self._service_interval_km

    @service_interval_km.setter
    def service_interval_km(self, value: int) -> None:
        self._service_interval_km = max(1000, int(value))

    @property
    def needs_maintenance(self) -> bool:
        """Return whether the car is currently flagged for maintenance."""
        return self._needs_maintenance

    @needs_maintenance.setter
    def needs_maintenance(self, value: bool) -> None:
        self._needs_maintenance = bool(value)

    @property
    def created_at(self) -> str:
        """Return ISO-8601 creation timestamp."""
        return self._created_at

    def is_duration_valid(self, days: int) -> bool:
        """Check whether a rental duration falls within allowed bounds."""
        return self._min_rent_period <= days <= self._max_rent_period

    def km_until_service(self) -> int:
        """Return remaining kilometres before scheduled service threshold."""
        next_due = self._last_service_mileage + self._service_interval_km
        return next_due - self._mileage

    def is_service_due(self) -> bool:
        """Return True if odometer has reached or exceeded the service threshold."""
        return self.km_until_service() <= 0

    def is_service_soon(self) -> bool:
        """Return True if vehicle is within the warning buffer of service."""
        return 0 < self.km_until_service() <= MAINTENANCE_WARNING_BUFFER_KM

    def is_bookable(self) -> bool:
        """Return True only if available now and not blocked by maintenance."""
        return self._available_now and not self._needs_maintenance

    @property
    def display_name(self) -> str:
        """Return formatted vehicle display label."""
        return f"{self._year} {self._make} {self._model}"
