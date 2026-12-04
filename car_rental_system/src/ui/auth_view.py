"""Authentication screen providing Login and Customer Registration tabs."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from tkinter import messagebox, ttk

from src.exceptions import CarRentalError
from src.models.enums import UserRole
from src.models.user import User
from src.services.auth_service import AuthService


class AuthView(ttk.Frame):
    """Login and registration view for Customers and Administrators."""

    def __init__(
        self,
        parent: tk.Widget,
        auth_service: AuthService,
        on_authenticated: Callable[[User], None],
    ) -> None:
        super().__init__(parent, padding=24)
        self._auth_service = auth_service
        self._on_authenticated = on_authenticated

        self._login_user_var = tk.StringVar()
        self._login_pass_var = tk.StringVar()

        self._reg_username_var = tk.StringVar()
        self._reg_email_var = tk.StringVar()
        self._reg_fullname_var = tk.StringVar()
        self._reg_license_var = tk.StringVar()
        self._reg_phone_var = tk.StringVar()
        self._reg_pass_var = tk.StringVar()
        self._reg_confirm_var = tk.StringVar()

        self._build_ui()

    def _build_ui(self) -> None:
        container = ttk.Frame(self)
        container.place(relx=0.5, rely=0.48, anchor="center")

        header = ttk.Label(
            container,
            text="DriveSmart Pro — Car Rental System",
            font=("Helvetica", 22, "bold"),
        )
        header.pack(pady=(0, 4))

        subtitle = ttk.Label(
            container,
            text="Smart Fleet Management, Dynamic Pricing & Predictive Telemetry",
            font=("Helvetica", 11),
        )
        subtitle.pack(pady=(0, 18))

        notebook = ttk.Notebook(container, width=480)
        notebook.pack(fill="both", expand=True)

        login_tab = ttk.Frame(notebook, padding=20)
        register_tab = ttk.Frame(notebook, padding=20)
        notebook.add(login_tab, text="  Sign In  ")
        notebook.add(register_tab, text="  Create Customer Account  ")

        self._build_login_tab(login_tab)
        self._build_register_tab(register_tab)

    def _build_login_tab(self, parent: ttk.Frame) -> None:
        ttk.Label(parent, text="Username or Email:").pack(anchor="w", pady=(4, 2))
        user_entry = ttk.Entry(parent, textvariable=self._login_user_var, width=40)
        user_entry.pack(fill="x", pady=(0, 10))
        user_entry.focus_set()

        ttk.Label(parent, text="Password:").pack(anchor="w", pady=(4, 2))
        pass_entry = ttk.Entry(parent, textvariable=self._login_pass_var, show="*", width=40)
        pass_entry.pack(fill="x", pady=(0, 14))
        pass_entry.bind("<Return>", lambda _event: self._handle_login())

        ttk.Button(
            parent,
            text="Sign In",
            style="Accent.TButton",
            command=self._handle_login,
        ).pack(fill="x", pady=(0, 14))

        demo_box = ttk.LabelFrame(parent, text="Quick Demo Credentials (Pre-seeded)", padding=10)
        demo_box.pack(fill="x")

        btn_row = ttk.Frame(demo_box)
        btn_row.pack(fill="x")
        ttk.Button(
            btn_row,
            text="Fill Demo Customer",
            command=lambda: self._fill_demo("customer", "CustomerPass123!"),
        ).pack(side="left", expand=True, fill="x", padx=(0, 6))
        ttk.Button(
            btn_row,
            text="Fill Demo Admin",
            command=lambda: self._fill_demo("admin", "AdminPassword123!"),
        ).pack(side="left", expand=True, fill="x")

    def _build_register_tab(self, parent: ttk.Frame) -> None:
        fields = [
            ("Username (min 3 chars):", self._reg_username_var, False),
            ("Email Address:", self._reg_email_var, False),
            ("Full Name:", self._reg_fullname_var, False),
            ("Driver License Number:", self._reg_license_var, False),
            ("Phone Number:", self._reg_phone_var, False),
            ("Password (min 6 chars):", self._reg_pass_var, True),
            ("Confirm Password:", self._reg_confirm_var, True),
        ]
        for label_text, var, is_secret in fields:
            ttk.Label(parent, text=label_text).pack(anchor="w", pady=(2, 1))
            ttk.Entry(
                parent,
                textvariable=var,
                show="*" if is_secret else "",
                width=40,
            ).pack(fill="x", pady=(0, 6))

        ttk.Button(
            parent,
            text="Register Customer Account",
            style="Accent.TButton",
            command=self._handle_register,
        ).pack(fill="x", pady=(8, 0))

    def _fill_demo(self, username: str, password: str) -> None:
        self._login_user_var.set(username)
        self._login_pass_var.set(password)

    def _handle_login(self) -> None:
        try:
            user = self._auth_service.login(
                self._login_user_var.get(),
                self._login_pass_var.get(),
            )
            self._on_authenticated(user)
        except CarRentalError as exc:
            messagebox.showerror("Sign In Failed", str(exc))

    def _handle_register(self) -> None:
        if self._reg_pass_var.get() != self._reg_confirm_var.get():
            messagebox.showerror("Registration Error", "Passwords do not match.")
            return
        try:
            user = self._auth_service.register_user(
                username=self._reg_username_var.get(),
                email=self._reg_email_var.get(),
                password=self._reg_pass_var.get(),
                role=UserRole.CUSTOMER,
                full_name=self._reg_fullname_var.get(),
                driver_license=self._reg_license_var.get(),
                phone=self._reg_phone_var.get(),
            )
            messagebox.showinfo(
                "Registration Successful",
                f"Welcome, {user.full_name}! Your customer account is ready.",
            )
            self._on_authenticated(user)
        except CarRentalError as exc:
            messagebox.showerror("Registration Failed", str(exc))
