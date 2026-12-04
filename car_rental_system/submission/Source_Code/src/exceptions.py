"""Domain-specific exception hierarchy for clear error handling across layers."""

from __future__ import annotations


class CarRentalError(Exception):
    """Base exception for all Car Rental System domain errors."""


class AuthenticationError(CarRentalError):
    """Raised when login credentials are invalid or authentication fails."""


class AuthorizationError(CarRentalError):
    """Raised when a user attempts an action outside their role privileges."""


class ValidationError(CarRentalError):
    """Raised when input data violates domain or business constraints."""


class NotFoundError(CarRentalError):
    """Raised when a requested entity does not exist."""


class ConflictError(CarRentalError):
    """Raised when an operation conflicts with existing state or bookings."""
