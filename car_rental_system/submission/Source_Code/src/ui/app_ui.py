"""Main application window controller coordinating Auth, Customer, and Admin views."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from src.app_context import AppContext
from src.config import APP_NAME, APP_VERSION
from src.models.enums import UserRole
from src.models.user import Admin, Customer, User
from src.ui.admin_view import AdminDashboardView
from src.ui.auth_view import AuthView
from src.ui.customer_view import CustomerDashboardView


class CarRentalApp:
    """Top-level Tkinter shell managing navigation and active user sessions."""

    def __init__(self, root: tk.Tk, context: AppContext) -> None:
        self._root = root
        self._ctx = context
        self._current_user: User | None = None
        self._active_frame: ttk.Frame | None = None

        self._root.title(f"{APP_NAME} (v{APP_VERSION})")
        self._root.geometry("1120x720")
        self._root.minsize(960, 620)

        style = ttk.Style()
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("Accent.TButton", font=("Helvetica", 10, "bold"))

        self._top_bar = ttk.Frame(self._root, padding=(12, 8))
        self._user_banner = ttk.Label(self._top_bar, font=("Helvetica", 11, "bold"))
        self._logout_btn = ttk.Button(self._top_bar, text="Sign Out", command=self._logout)

        self._content_host = ttk.Frame(self._root)
        self._content_host.pack(fill="both", expand=True)

        self._show_auth_view()

    def _clear_active_view(self) -> None:
        if self._active_frame is not None:
            self._active_frame.destroy()
            self._active_frame = None

    def _show_auth_view(self) -> None:
        self._top_bar.pack_forget()
        self._clear_active_view()
        self._active_frame = AuthView(
            self._content_host,
            auth_service=self._ctx.auth_service,
            on_authenticated=self._on_authenticated,
        )
        self._active_frame.pack(fill="both", expand=True)

    def _on_authenticated(self, user: User) -> None:
        self._current_user = user
        self._clear_active_view()

        role_badge = "ADMIN" if user.role == UserRole.ADMIN else "CUSTOMER"
        extra = (
            f" | Loyalty Points: {user.loyalty_points}"
            if isinstance(user, Customer)
            else f" | Staff ID: {user.staff_id}"
            if isinstance(user, Admin)
            else ""
        )
        self._user_banner.configure(
            text=f"{APP_NAME}  |  Signed in as: {user.full_name} [{role_badge}]{extra}"
        )
        self._user_banner.pack(side="left")
        self._logout_btn.pack(side="right")
        self._top_bar.pack(side="top", fill="x", before=self._content_host)

        if isinstance(user, Admin):
            self._active_frame = AdminDashboardView(self._content_host, self._ctx, user)
        elif isinstance(user, Customer):
            self._active_frame = CustomerDashboardView(self._content_host, self._ctx, user)
        else:
            raise TypeError(f"Unsupported user type: {type(user)}")
        self._active_frame.pack(fill="both", expand=True)

    def _logout(self) -> None:
        self._current_user = None
        self._show_auth_view()
