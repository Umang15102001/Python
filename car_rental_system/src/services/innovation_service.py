"""Innovative Solutions service: Smart Recommender, IoT Telemetry, & Waitlist."""

from __future__ import annotations

from dataclasses import dataclass

from src.exceptions import NotFoundError
from src.models.car import Car
from src.models.enums import CarCategory, EventType
from src.models.notification import Notification, WaitlistEntry
from src.models.user import User
from src.patterns.observer import RentalEventBus
from src.repositories.car_repository import CarRepository
from src.repositories.notification_repository import NotificationRepository
from src.services.auth_service import AuthService


@dataclass(frozen=True)
class RecommendedCar:
    """Scored vehicle match produced by the Smart Vehicle Recommender."""

    car: Car
    match_score: float
    rationale: str


class InnovationService:
    """Provides smart vehicle matching, telemetry maintenance resolution, and waitlist alerts."""

    def __init__(
        self,
        car_repo: CarRepository,
        notification_repo: NotificationRepository,
        event_bus: RentalEventBus,
    ) -> None:
        self._car_repo = car_repo
        self._notification_repo = notification_repo
        self._event_bus = event_bus

    def recommend_cars(
        self,
        customer: User,
        trip_days: int,
        max_daily_budget: float,
        preferred_category: CarCategory | str | None = None,
        prioritize_eco: bool = True,
    ) -> list[RecommendedCar]:
        """Rank available cars by trip duration fit, budget efficiency, and Eco-Score."""
        AuthService.require_permission(customer, "recommender:use")
        bookable_cars = self._car_repo.list_all(only_available=True)
        resolved_pref = (
            preferred_category.value
            if isinstance(preferred_category, CarCategory)
            else preferred_category
        )

        ranked: list[RecommendedCar] = []
        for car in bookable_cars:
            if not car.is_duration_valid(trip_days):
                continue

            score = 0.0
            reasons: list[str] = []

            # Budget scoring (40 pts max)
            if car.daily_rate <= max_daily_budget:
                savings_ratio = (max_daily_budget - car.daily_rate) / max(1.0, max_daily_budget)
                score += 30.0 + (10.0 * savings_ratio)
                reasons.append("Within budget")
            else:
                overage = (car.daily_rate - max_daily_budget) / max(1.0, max_daily_budget)
                if overage > 0.25:
                    continue
                score += 12.0
                reasons.append("Slightly above budget")

            # Category preference match (25 pts)
            if resolved_pref and resolved_pref != "Any":
                if car.category.value == resolved_pref:
                    score += 25.0
                    reasons.append(f"Matches {resolved_pref}")
            else:
                score += 15.0

            # Sustainability / Eco-Score weighting (up to 30 pts)
            eco_weight = 0.30 if prioritize_eco else 0.15
            score += car.eco_score * eco_weight
            if car.eco_score >= 85:
                reasons.append(f"High Eco-Score ({car.eco_score}/100)")

            # Lower mileage bonus (5 pts)
            if car.mileage < 40_000:
                score += 5.0
                reasons.append("Low mileage")

            ranked.append(
                RecommendedCar(
                    car=car,
                    match_score=round(score, 1),
                    rationale=", ".join(reasons) or "Good overall fit",
                )
            )

        ranked.sort(key=lambda item: item.match_score, reverse=True)
        return ranked

    def join_waitlist(self, customer: User, car_id: int) -> WaitlistEntry:
        """Allow a customer to watch an unavailable car for automatic availability alerts."""
        AuthService.require_permission(customer, "waitlist:join")
        if customer.user_id is None:
            raise ValueError("Customer must be persisted.")
        car = self._car_repo.get_by_id(car_id)
        if car is None:
            raise NotFoundError(f"Car ID {car_id} not found.")
        entry = self._notification_repo.add_to_waitlist(
            WaitlistEntry(customer_id=customer.user_id, car_id=car_id, car_label=car.display_name)
        )
        return entry

    def list_waitlist(self, customer: User) -> list[WaitlistEntry]:
        """List vehicles currently watched by the customer."""
        if customer.user_id is None:
            return []
        return self._notification_repo.list_waitlist_for_customer(customer.user_id)

    def complete_maintenance(self, admin: User, car_id: int) -> Car:
        """Admin-only: Log completed vehicle servicing and notify waitlisted customers."""
        AuthService.require_permission(admin, "telemetry:manage")
        car = self._car_repo.get_by_id(car_id)
        if car is None:
            raise NotFoundError(f"Car ID {car_id} not found.")

        car.last_service_mileage = car.mileage
        car.needs_maintenance = False
        car.available_now = True
        updated = self._car_repo.update(car)

        self._event_bus.publish(
            EventType.CAR_AVAILABLE,
            {"car_id": updated.car_id, "car_label": updated.display_name},
        )
        return updated

    def get_notifications(self, user: User, unread_only: bool = False) -> list[Notification]:
        """Retrieve user notifications."""
        if user.user_id is None:
            return []
        return self._notification_repo.list_for_user(user.user_id, unread_only=unread_only)

    def mark_notifications_read(self, user: User) -> None:
        """Mark all notifications for the current user as read."""
        if user.user_id is not None:
            self._notification_repo.mark_all_read(user.user_id)
