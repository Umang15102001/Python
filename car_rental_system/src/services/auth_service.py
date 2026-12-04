"""Authentication, password hashing, and role-based access control service."""

from __future__ import annotations

import hashlib
import hmac
import os

from src.config import PBKDF2_ITERATIONS
from src.exceptions import AuthenticationError, AuthorizationError, ConflictError, ValidationError
from src.models.enums import UserRole
from src.models.user import User
from src.patterns.user_factory import UserFactory
from src.repositories.user_repository import UserRepository


class AuthService:
    """Manages user registration, credential verification, and RBAC permission checks."""

    def __init__(self, user_repo: UserRepository) -> None:
        self._user_repo = user_repo

    @staticmethod
    def _hash_password(password: str, salt: str | None = None) -> tuple[str, str]:
        """Derive a salted PBKDF2-HMAC-SHA256 hash for secure credential storage."""
        if len(password) < 6:
            raise ValidationError("Password must be at least 6 characters long.")
        resolved_salt = salt or os.urandom(16).hex()
        digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(resolved_salt),
            PBKDF2_ITERATIONS,
        ).hex()
        return digest, resolved_salt

    @staticmethod
    def verify_password(password: str, expected_hash: str, salt: str) -> bool:
        """Verify plaintext password against stored hash in constant time."""
        digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt),
            PBKDF2_ITERATIONS,
        ).hex()
        return hmac.compare_digest(digest, expected_hash)

    @staticmethod
    def require_permission(user: User, permission: str) -> None:
        """Enforce RBAC capability checks before executing privileged operations."""
        if not user.has_permission(permission):
            raise AuthorizationError(
                f"Role '{user.role.value}' is not authorized for '{permission}'."
            )

    def register_user(
        self,
        username: str,
        email: str,
        password: str,
        role: UserRole = UserRole.CUSTOMER,
        full_name: str = "",
        driver_license: str = "",
        phone: str = "",
        staff_id: str = "ADM-001",
    ) -> User:
        """Register a new Customer or Admin account via UserFactory."""
        if self._user_repo.get_by_username(username) is not None:
            raise ConflictError(f"Username '{username}' is already taken.")
        if self._user_repo.get_by_email(email) is not None:
            raise ConflictError(f"Email '{email}' is already registered.")

        pw_hash, salt = self._hash_password(password)
        user = UserFactory.create_user(
            role,
            {
                "username": username,
                "email": email,
                "password_hash": pw_hash,
                "salt": salt,
                "full_name": full_name,
                "driver_license": driver_license,
                "phone": phone,
                "staff_id": staff_id,
            },
        )
        return self._user_repo.create(user)

    def login(self, username_or_email: str, password: str) -> User:
        """Authenticate a user by username or email and return the hydrated User entity."""
        identifier = username_or_email.strip()
        if not identifier or not password:
            raise AuthenticationError("Username/email and password are required.")

        user = self._user_repo.get_by_username(identifier)
        if user is None:
            user = self._user_repo.get_by_email(identifier)
        if user is None or not self.verify_password(password, user.password_hash, user.salt):
            raise AuthenticationError("Invalid username/email or password.")
        return user
