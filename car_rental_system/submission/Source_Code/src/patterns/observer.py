"""Observer pattern: Event bus and concrete notification/maintenance observers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections import defaultdict
from typing import TYPE_CHECKING, Any

from src.models.enums import EventType
from src.models.notification import Notification

if TYPE_CHECKING:
    from src.repositories.notification_repository import NotificationRepository
    from src.repositories.user_repository import UserRepository


class EventObserver(ABC):
    """Observer interface invoked when subscribed domain events occur."""

    @abstractmethod
    def update(self, event_type: EventType, payload: dict[str, Any]) -> None:
        """Handle an emitted domain event payload."""


class RentalEventBus:
    """Subject managing observer subscriptions and synchronous event dispatch."""

    def __init__(self) -> None:
        self._subscribers: dict[EventType, list[EventObserver]] = defaultdict(list)

    def subscribe(self, event_type: EventType, observer: EventObserver) -> None:
        """Register an observer for a specific EventType without duplicates."""
        if observer not in self._subscribers[event_type]:
            self._subscribers[event_type].append(observer)

    def unsubscribe(self, event_type: EventType, observer: EventObserver) -> None:
        """Detach a registered observer."""
        if observer in self._subscribers[event_type]:
            self._subscribers[event_type].remove(observer)

    def publish(self, event_type: EventType, payload: dict[str, Any]) -> None:
        """Notify all observers subscribed to the published EventType."""
        for observer in list(self._subscribers.get(event_type, [])):
            observer.update(event_type, payload)


class CustomerNotificationObserver(EventObserver):
    """Persists customer alerts whenever booking statuses change."""

    def __init__(self, notification_repo: NotificationRepository) -> None:
        self._notification_repo = notification_repo

    def update(self, event_type: EventType, payload: dict[str, Any]) -> None:
        """Record a customer-facing notification for booking lifecycle updates."""
        customer_id = payload.get("customer_id")
        if customer_id is None:
            return
        car_label = payload.get("car_label", "your selected vehicle")
        booking_id = payload.get("booking_id", "")
        reason = payload.get("admin_comment", "")

        if event_type == EventType.BOOKING_APPROVED:
            msg = f"Booking #{booking_id} for {car_label} has been APPROVED."
        elif event_type == EventType.BOOKING_REJECTED:
            detail = f" Reason: {reason}" if reason else ""
            msg = f"Booking #{booking_id} for {car_label} was REJECTED.{detail}"
        elif event_type == EventType.BOOKING_COMPLETED:
            msg = (
                f"Booking #{booking_id} for {car_label} is COMPLETED. "
                f"You earned {payload.get('points_earned', 0)} loyalty points!"
            )
        elif event_type == EventType.BOOKING_CREATED:
            msg = f"Booking #{booking_id} for {car_label} submitted and awaiting Admin approval."
        else:
            return

        self._notification_repo.create_notification(
            Notification(user_id=int(customer_id), message=msg, event_type=event_type.value)
        )


class WaitlistNotificationObserver(EventObserver):
    """Notifies customers on a vehicle's waitlist when that vehicle becomes available."""

    def __init__(self, notification_repo: NotificationRepository) -> None:
        self._notification_repo = notification_repo

    def update(self, event_type: EventType, payload: dict[str, Any]) -> None:
        """Alert waitlisted customers and clear delivered watchlist entries."""
        if event_type != EventType.CAR_AVAILABLE:
            return
        car_id = payload.get("car_id")
        if car_id is None:
            return
        car_label = payload.get("car_label", f"Car #{car_id}")
        entries = self._notification_repo.get_waitlist_by_car(int(car_id))
        for entry in entries:
            self._notification_repo.create_notification(
                Notification(
                    user_id=entry.customer_id,
                    message=(
                        f"Good news! Waitlisted vehicle {car_label} is now available for booking."
                    ),
                    event_type=event_type.value,
                )
            )
        if entries:
            self._notification_repo.clear_waitlist_for_car(int(car_id))


class FleetMaintenanceObserver(EventObserver):
    """Notifies all administrators when IoT telemetry detects a vehicle needing service."""

    def __init__(
        self,
        notification_repo: NotificationRepository,
        user_repo: UserRepository,
    ) -> None:
        self._notification_repo = notification_repo
        self._user_repo = user_repo

    def update(self, event_type: EventType, payload: dict[str, Any]) -> None:
        """Broadcast maintenance warning notifications to all admin accounts."""
        if event_type != EventType.MAINTENANCE_ALERT:
            return
        car_label = payload.get("car_label", f"Car #{payload.get('car_id', '?')}")
        mileage = payload.get("mileage", 0)
        admins = self._user_repo.list_admins()
        for admin in admins:
            if admin.user_id is None:
                continue
            self._notification_repo.create_notification(
                Notification(
                    user_id=admin.user_id,
                    message=(
                        f"Telemetry Alert: {car_label} reached {mileage:,} km "
                        "and requires scheduled maintenance."
                    ),
                    event_type=event_type.value,
                )
            )
