"""Rental booking workflow, fee calculation, and admin approval service."""

from __future__ import annotations

from datetime import date, datetime

from src.exceptions import ConflictError, NotFoundError, ValidationError
from src.models.booking import Booking, FeeBreakdown
from src.models.enums import BookingStatus, EventType
from src.models.user import Customer, User
from src.patterns.observer import RentalEventBus
from src.patterns.pricing_strategy import PricingStrategy, SmartDynamicPricingStrategy
from src.repositories.booking_repository import BookingRepository
from src.repositories.car_repository import CarRepository
from src.repositories.user_repository import UserRepository
from src.services.auth_service import AuthService


class BookingService:
    """Orchestrates customer bookings, pricing strategies, and admin decisions."""

    def __init__(
        self,
        booking_repo: BookingRepository,
        car_repo: CarRepository,
        user_repo: UserRepository,
        event_bus: RentalEventBus,
        pricing_strategy: PricingStrategy | None = None,
    ) -> None:
        self._booking_repo = booking_repo
        self._car_repo = car_repo
        self._user_repo = user_repo
        self._event_bus = event_bus
        self._pricing_strategy = pricing_strategy or SmartDynamicPricingStrategy()

    @property
    def pricing_strategy(self) -> PricingStrategy:
        """Return active pricing strategy."""
        return self._pricing_strategy

    @pricing_strategy.setter
    def pricing_strategy(self, strategy: PricingStrategy) -> None:
        """Allow swapping PricingStrategy dynamically at runtime."""
        self._pricing_strategy = strategy

    def calculate_quote(
        self,
        customer: User,
        car_id: int,
        start_date: date,
        end_date: date,
        add_ons: list[str] | None = None,
    ) -> FeeBreakdown:
        """Validate dates/duration and return an itemized rental quote."""
        if end_date < start_date:
            raise ValidationError("End date must be on or after the start date.")

        car = self._car_repo.get_by_id(car_id)
        if car is None:
            raise NotFoundError(f"Car ID {car_id} not found.")

        duration = (end_date - start_date).days + 1
        if not car.is_duration_valid(duration):
            raise ValidationError(
                f"Rental duration ({duration} days) must be between "
                f"{car.min_rent_period} and {car.max_rent_period} days for {car.display_name}."
            )

        loyalty_pts = customer.loyalty_points if isinstance(customer, Customer) else 0
        return self._pricing_strategy.calculate_fee(
            car=car,
            start_date=start_date,
            end_date=end_date,
            add_ons=add_ons or [],
            customer_loyalty_points=loyalty_pts,
        )

    def create_booking(
        self,
        customer: User,
        car_id: int,
        start_date: date,
        end_date: date,
        driver_license: str,
        pickup_notes: str = "",
        add_ons: list[str] | None = None,
    ) -> Booking:
        """Customer-only: Submit a validated rental booking request."""
        AuthService.require_permission(customer, "booking:create")
        if customer.user_id is None:
            raise ValidationError("Customer account must be persisted before booking.")
        if start_date < date.today():
            raise ValidationError("Start date cannot be in the past.")

        car = self._car_repo.get_by_id(car_id)
        if car is None:
            raise NotFoundError(f"Car ID {car_id} not found.")
        if not car.is_bookable():
            reason = "under maintenance" if car.needs_maintenance else "currently unavailable"
            raise ConflictError(f"{car.display_name} is {reason} and cannot be booked.")

        if self._booking_repo.has_approved_overlap(car_id, start_date, end_date):
            raise ConflictError(
                f"{car.display_name} is already booked for overlapping dates "
                f"({start_date.isoformat()} to {end_date.isoformat()})."
            )

        breakdown = self.calculate_quote(customer, car_id, start_date, end_date, add_ons)
        booking = Booking(
            customer_id=customer.user_id,
            car_id=car_id,
            start_date=start_date,
            end_date=end_date,
            driver_license_snapshot=driver_license,
            pickup_notes=pickup_notes,
            add_ons=add_ons or [],
            fee_breakdown=breakdown,
            status=BookingStatus.PENDING,
            car_label=car.display_name,
            customer_name=customer.full_name,
        )
        saved = self._booking_repo.create(booking)
        self._event_bus.publish(
            EventType.BOOKING_CREATED,
            {
                "booking_id": saved.booking_id,
                "customer_id": saved.customer_id,
                "car_id": saved.car_id,
                "car_label": car.display_name,
            },
        )
        return saved

    def approve_booking(
        self,
        admin: User,
        booking_id: int,
        admin_comment: str = "Approved by Fleet Operations.",
    ) -> Booking:
        """Admin-only: Approve a PENDING booking if no schedule conflicts exist."""
        AuthService.require_permission(admin, "booking:approve")
        booking = self._booking_repo.get_by_id(booking_id)
        if booking is None:
            raise NotFoundError(f"Booking #{booking_id} not found.")
        if booking.status != BookingStatus.PENDING:
            raise ConflictError(
                f"Only PENDING bookings can be approved (currently {booking.status.value})."
            )

        if self._booking_repo.has_approved_overlap(
            booking.car_id,
            booking.start_date,
            booking.end_date,
            exclude_booking_id=booking_id,
        ):
            raise ConflictError("Cannot approve: another approved booking overlaps these dates.")

        now = datetime.now().isoformat(timespec="seconds")
        self._booking_repo.update_status(booking_id, BookingStatus.APPROVED, admin_comment, now)

        car = self._car_repo.get_by_id(booking.car_id)
        if car is not None:
            car.available_now = False
            self._car_repo.update(car)

        self._event_bus.publish(
            EventType.BOOKING_APPROVED,
            {
                "booking_id": booking_id,
                "customer_id": booking.customer_id,
                "car_id": booking.car_id,
                "car_label": booking.car_label,
                "admin_comment": admin_comment,
            },
        )
        updated = self._booking_repo.get_by_id(booking_id)
        assert updated is not None
        return updated

    def reject_booking(
        self,
        admin: User,
        booking_id: int,
        admin_comment: str = "Request declined by administrator.",
    ) -> Booking:
        """Admin-only: Reject a PENDING booking and notify the customer."""
        AuthService.require_permission(admin, "booking:reject")
        booking = self._booking_repo.get_by_id(booking_id)
        if booking is None:
            raise NotFoundError(f"Booking #{booking_id} not found.")
        if booking.status != BookingStatus.PENDING:
            raise ConflictError(
                f"Only PENDING bookings can be rejected (currently {booking.status.value})."
            )

        now = datetime.now().isoformat(timespec="seconds")
        self._booking_repo.update_status(booking_id, BookingStatus.REJECTED, admin_comment, now)
        self._event_bus.publish(
            EventType.BOOKING_REJECTED,
            {
                "booking_id": booking_id,
                "customer_id": booking.customer_id,
                "car_id": booking.car_id,
                "car_label": booking.car_label,
                "admin_comment": admin_comment,
            },
        )
        updated = self._booking_repo.get_by_id(booking_id)
        assert updated is not None
        return updated

    def cancel_booking(self, customer: User, booking_id: int) -> Booking:
        """Customer-only: Cancel own PENDING booking."""
        AuthService.require_permission(customer, "booking:cancel_own")
        booking = self._booking_repo.get_by_id(booking_id)
        if booking is None:
            raise NotFoundError(f"Booking #{booking_id} not found.")
        if booking.customer_id != customer.user_id:
            raise ValidationError("You can only cancel your own bookings.")
        if booking.status != BookingStatus.PENDING:
            raise ConflictError("Only PENDING bookings can be cancelled.")

        now = datetime.now().isoformat(timespec="seconds")
        self._booking_repo.update_status(
            booking_id,
            BookingStatus.CANCELLED,
            "Cancelled by customer.",
            now,
        )
        updated = self._booking_repo.get_by_id(booking_id)
        assert updated is not None
        return updated

    def complete_booking(
        self,
        admin: User,
        booking_id: int,
        trip_mileage_added: int = 0,
    ) -> Booking:
        """Admin-only: Mark an APPROVED rental returned, update telemetry, and award loyalty."""
        AuthService.require_permission(admin, "booking:complete")
        if trip_mileage_added < 0:
            raise ValidationError("Trip mileage added cannot be negative.")
        booking = self._booking_repo.get_by_id(booking_id)
        if booking is None:
            raise NotFoundError(f"Booking #{booking_id} not found.")
        if booking.status != BookingStatus.APPROVED:
            raise ConflictError("Only APPROVED bookings can be marked as completed.")

        now = datetime.now().isoformat(timespec="seconds")
        self._booking_repo.update_status(
            booking_id,
            BookingStatus.COMPLETED,
            f"Vehicle returned (+{trip_mileage_added} km).",
            now,
        )

        # Award 10 loyalty points per rental day
        points_earned = booking.duration_days * 10
        self._user_repo.add_loyalty_points(booking.customer_id, points_earned)

        car = self._car_repo.get_by_id(booking.car_id)
        if car is not None:
            car.mileage = car.mileage + trip_mileage_added
            if car.is_service_due():
                car.needs_maintenance = True
                car.available_now = False
            else:
                car.available_now = True
            self._car_repo.update(car)

            if car.needs_maintenance:
                self._event_bus.publish(
                    EventType.MAINTENANCE_ALERT,
                    {
                        "car_id": car.car_id,
                        "car_label": car.display_name,
                        "mileage": car.mileage,
                    },
                )
            elif car.is_bookable():
                self._event_bus.publish(
                    EventType.CAR_AVAILABLE,
                    {"car_id": car.car_id, "car_label": car.display_name},
                )

        self._event_bus.publish(
            EventType.BOOKING_COMPLETED,
            {
                "booking_id": booking_id,
                "customer_id": booking.customer_id,
                "car_id": booking.car_id,
                "car_label": booking.car_label,
                "points_earned": points_earned,
            },
        )
        updated = self._booking_repo.get_by_id(booking_id)
        assert updated is not None
        return updated

    def list_customer_bookings(self, customer: User) -> list[Booking]:
        """List all bookings for the signed-in customer."""
        AuthService.require_permission(customer, "booking:view_own")
        if customer.user_id is None:
            return []
        return self._booking_repo.list_by_customer(customer.user_id)

    def list_all_bookings(
        self,
        admin: User,
        status_filter: BookingStatus | None = None,
    ) -> list[Booking]:
        """Admin-only: List all system bookings with optional status filter."""
        AuthService.require_permission(admin, "booking:view_all")
        return self._booking_repo.list_all(status_filter=status_filter)
