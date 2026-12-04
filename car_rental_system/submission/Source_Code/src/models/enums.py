"""Domain enumerations for roles, booking lifecycle, categories, and events."""

from __future__ import annotations

from enum import StrEnum


class UserRole(StrEnum):
    """Supported user roles with distinct RBAC privileges."""

    CUSTOMER = "customer"
    ADMIN = "admin"


class BookingStatus(StrEnum):
    """Lifecycle states for a car rental booking request."""

    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    CANCELLED = "CANCELLED"
    COMPLETED = "COMPLETED"


class CarCategory(StrEnum):
    """Vehicle classifications used for filtering and smart recommendations."""

    ECONOMY = "Economy"
    SEDAN = "Sedan"
    SUV = "SUV"
    ELECTRIC = "Electric"
    LUXURY = "Luxury"


class EventType(StrEnum):
    """Observer pattern event channels emitted across the system."""

    BOOKING_CREATED = "BOOKING_CREATED"
    BOOKING_APPROVED = "BOOKING_APPROVED"
    BOOKING_REJECTED = "BOOKING_REJECTED"
    BOOKING_CANCELLED = "BOOKING_CANCELLED"
    BOOKING_COMPLETED = "BOOKING_COMPLETED"
    CAR_AVAILABLE = "CAR_AVAILABLE"
    MAINTENANCE_ALERT = "MAINTENANCE_ALERT"
