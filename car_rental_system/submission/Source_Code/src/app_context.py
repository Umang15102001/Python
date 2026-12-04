"""Dependency-injection container wiring Singleton DB, Observers, Repositories, and Services."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from src.models.enums import EventType
from src.patterns.db_manager import DatabaseManager
from src.patterns.observer import (
    CustomerNotificationObserver,
    FleetMaintenanceObserver,
    RentalEventBus,
    WaitlistNotificationObserver,
)
from src.patterns.pricing_strategy import SmartDynamicPricingStrategy
from src.repositories.booking_repository import BookingRepository
from src.repositories.car_repository import CarRepository
from src.repositories.notification_repository import NotificationRepository
from src.repositories.user_repository import UserRepository
from src.services.auth_service import AuthService
from src.services.booking_service import BookingService
from src.services.car_service import CarService
from src.services.innovation_service import InnovationService
from src.services.seed_service import seed_initial_data


@dataclass
class AppContext:
    """Holds initialized services and repositories for UI or test orchestration."""

    db_manager: DatabaseManager
    event_bus: RentalEventBus
    user_repo: UserRepository
    car_repo: CarRepository
    booking_repo: BookingRepository
    notification_repo: NotificationRepository
    auth_service: AuthService
    car_service: CarService
    booking_service: BookingService
    innovation_service: InnovationService


def build_app_context(db_path: Path | str | None = None, seed: bool = True) -> AppContext:
    """Construct and wire all application layers cleanly."""
    db_manager = DatabaseManager.get_instance(db_path=db_path)
    user_repo = UserRepository(db_manager)
    car_repo = CarRepository(db_manager)
    booking_repo = BookingRepository(db_manager)
    notification_repo = NotificationRepository(db_manager)

    event_bus = RentalEventBus()
    customer_observer = CustomerNotificationObserver(notification_repo)
    waitlist_observer = WaitlistNotificationObserver(notification_repo)
    maintenance_observer = FleetMaintenanceObserver(notification_repo, user_repo)

    for event in (
        EventType.BOOKING_CREATED,
        EventType.BOOKING_APPROVED,
        EventType.BOOKING_REJECTED,
        EventType.BOOKING_COMPLETED,
    ):
        event_bus.subscribe(event, customer_observer)
    event_bus.subscribe(EventType.CAR_AVAILABLE, waitlist_observer)
    event_bus.subscribe(EventType.MAINTENANCE_ALERT, maintenance_observer)

    auth_service = AuthService(user_repo)
    car_service = CarService(car_repo, booking_repo, event_bus)
    booking_service = BookingService(
        booking_repo=booking_repo,
        car_repo=car_repo,
        user_repo=user_repo,
        event_bus=event_bus,
        pricing_strategy=SmartDynamicPricingStrategy(),
    )
    innovation_service = InnovationService(car_repo, notification_repo, event_bus)

    if seed:
        seed_initial_data(auth_service, car_service, user_repo, car_repo)

    return AppContext(
        db_manager=db_manager,
        event_bus=event_bus,
        user_repo=user_repo,
        car_repo=car_repo,
        booking_repo=booking_repo,
        notification_repo=notification_repo,
        auth_service=auth_service,
        car_service=car_service,
        booking_service=booking_service,
        innovation_service=innovation_service,
    )
