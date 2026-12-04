"""Car fleet management service enforcing RBAC and telemetry checks."""

from __future__ import annotations

from src.exceptions import ConflictError, NotFoundError
from src.models.car import Car
from src.models.enums import CarCategory, EventType
from src.models.user import User
from src.patterns.observer import RentalEventBus
from src.repositories.booking_repository import BookingRepository
from src.repositories.car_repository import CarRepository
from src.services.auth_service import AuthService


class CarService:
    """Provides fleet CRUD for Admins and browsing/search for Customers."""

    def __init__(
        self,
        car_repo: CarRepository,
        booking_repo: BookingRepository,
        event_bus: RentalEventBus,
    ) -> None:
        self._car_repo = car_repo
        self._booking_repo = booking_repo
        self._event_bus = event_bus

    def add_car(
        self,
        actor: User,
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
        last_service_mileage: int | None = None,
        service_interval_km: int = 10000,
    ) -> Car:
        """Admin-only: Create a new vehicle record and emit maintenance alerts if due."""
        AuthService.require_permission(actor, "car:create")
        resolved_last_service = mileage if last_service_mileage is None else last_service_mileage
        car = Car(
            make=make,
            model=model,
            year=year,
            mileage=mileage,
            available_now=available_now,
            min_rent_period=min_rent_period,
            max_rent_period=max_rent_period,
            daily_rate=daily_rate,
            category=category,
            fuel_type=fuel_type,
            eco_score=eco_score,
            last_service_mileage=resolved_last_service,
            service_interval_km=service_interval_km,
        )
        created = self._car_repo.create(car)
        if created.needs_maintenance:
            self._event_bus.publish(
                EventType.MAINTENANCE_ALERT,
                {
                    "car_id": created.car_id,
                    "car_label": created.display_name,
                    "mileage": created.mileage,
                },
            )
        return created

    def update_car(
        self,
        actor: User,
        car_id: int,
        make: str,
        model: str,
        year: int,
        mileage: int,
        available_now: bool,
        min_rent_period: int,
        max_rent_period: int,
        daily_rate: float,
        category: CarCategory | str,
        fuel_type: str,
        eco_score: int,
        needs_maintenance: bool | None = None,
    ) -> Car:
        """Admin-only: Update vehicle details and notify waitlist if car becomes bookable."""
        AuthService.require_permission(actor, "car:update")
        car = self._car_repo.get_by_id(car_id)
        if car is None:
            raise NotFoundError(f"Car ID {car_id} not found.")

        was_bookable = car.is_bookable()
        car.make = make
        car.model = model
        car.year = year
        car.mileage = mileage
        car.available_now = available_now
        car.set_rent_period_bounds(min_rent_period, max_rent_period)
        car.daily_rate = daily_rate
        car.category = category
        car.fuel_type = fuel_type
        car.eco_score = eco_score
        if needs_maintenance is not None:
            car.needs_maintenance = needs_maintenance
        elif car.is_service_due():
            car.needs_maintenance = True

        updated = self._car_repo.update(car)

        if not was_bookable and updated.is_bookable():
            self._event_bus.publish(
                EventType.CAR_AVAILABLE,
                {"car_id": updated.car_id, "car_label": updated.display_name},
            )
        if updated.needs_maintenance:
            self._event_bus.publish(
                EventType.MAINTENANCE_ALERT,
                {
                    "car_id": updated.car_id,
                    "car_label": updated.display_name,
                    "mileage": updated.mileage,
                },
            )
        return updated

    def delete_car(self, actor: User, car_id: int) -> None:
        """Admin-only: Remove a car unless it has active APPROVED bookings."""
        AuthService.require_permission(actor, "car:delete")
        car = self._car_repo.get_by_id(car_id)
        if car is None:
            raise NotFoundError(f"Car ID {car_id} not found.")
        if self._booking_repo.has_active_approved_for_car(car_id):
            raise ConflictError(
                f"Cannot delete {car.display_name} while it has active APPROVED bookings."
            )
        self._car_repo.delete(car_id)

    def get_car(self, car_id: int) -> Car:
        """Fetch a single car or raise NotFoundError."""
        car = self._car_repo.get_by_id(car_id)
        if car is None:
            raise NotFoundError(f"Car ID {car_id} not found.")
        return car

    def list_cars(
        self,
        only_available: bool = False,
        category: str | None = None,
        max_rate: float | None = None,
        query: str | None = None,
    ) -> list[Car]:
        """List fleet vehicles with optional availability and attribute filtering."""
        if category or max_rate is not None or query:
            return self._car_repo.search_available(
                category=category,
                max_rate=max_rate,
                query=query,
                only_bookable=only_available,
            )
        return self._car_repo.list_all(only_available=only_available)
