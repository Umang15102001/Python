"""Administrator dashboard view for fleet CRUD, booking approvals, and telemetry."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from src.app_context import AppContext
from src.exceptions import CarRentalError
from src.models.enums import BookingStatus, CarCategory
from src.models.user import Admin


class AdminDashboardView(ttk.Frame):
    """Fleet & booking administration workspace for authenticated Admins."""

    def __init__(self, parent: tk.Widget, context: AppContext, admin: Admin) -> None:
        super().__init__(parent, padding=12)
        self._ctx = context
        self._admin = admin
        self._editing_car_id: int | None = None

        self._make_var = tk.StringVar()
        self._model_var = tk.StringVar()
        self._year_var = tk.StringVar(value="2024")
        self._mileage_var = tk.StringVar(value="10000")
        self._min_days_var = tk.StringVar(value="1")
        self._max_days_var = tk.StringVar(value="30")
        self._rate_var = tk.StringVar(value="85.0")
        self._cat_var = tk.StringVar(value=CarCategory.SEDAN.value)
        self._fuel_var = tk.StringVar(value="Petrol")
        self._eco_var = tk.StringVar(value="80")
        self._avail_var = tk.BooleanVar(value=True)
        self._maint_var = tk.BooleanVar(value=False)

        self._booking_filter_var = tk.StringVar(value="ALL")

        self._build_ui()
        self.refresh_all()

    def _build_ui(self) -> None:
        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True)

        fleet_tab = ttk.Frame(notebook, padding=10)
        bookings_tab = ttk.Frame(notebook, padding=10)
        telemetry_tab = ttk.Frame(notebook, padding=10)

        notebook.add(fleet_tab, text="  Fleet Management (Cars)  ")
        notebook.add(bookings_tab, text="  Rental Booking Requests  ")
        notebook.add(telemetry_tab, text="  Telemetry & Admin Alerts  ")

        self._build_fleet_tab(fleet_tab)
        self._build_bookings_tab(bookings_tab)
        self._build_telemetry_tab(telemetry_tab)

    def _build_fleet_tab(self, parent: ttk.Frame) -> None:
        paned = ttk.PanedWindow(parent, orient="horizontal")
        paned.pack(fill="both", expand=True)

        left = ttk.Frame(paned)
        right = ttk.LabelFrame(paned, text="Add / Edit Car Record", padding=10)
        paned.add(left, weight=3)
        paned.add(right, weight=2)

        cols = ("id", "vehicle", "year", "mileage", "avail", "period", "rate", "maint")
        self._car_tree = ttk.Treeview(left, columns=cols, show="headings", height=16)
        for col, label, width in (
            ("id", "ID", 40),
            ("vehicle", "Make & Model", 160),
            ("year", "Year", 55),
            ("mileage", "Mileage", 80),
            ("avail", "Available", 75),
            ("period", "Min-Max", 75),
            ("rate", "Rate/Day", 75),
            ("maint", "Telemetry", 100),
        ):
            self._car_tree.heading(col, text=label)
            self._car_tree.column(col, width=width, anchor="w" if col == "vehicle" else "center")
        self._car_tree.pack(fill="both", expand=True, pady=(0, 8))
        self._car_tree.bind("<<TreeviewSelect>>", self._load_selected_car)

        left_btns = ttk.Frame(left)
        left_btns.pack(fill="x")
        ttk.Button(left_btns, text="New Car Form", command=self._clear_car_form).pack(side="left")
        ttk.Button(left_btns, text="Complete Service", command=self._complete_maintenance).pack(
            side="left", padx=8
        )
        ttk.Button(left_btns, text="Delete Selected Car", command=self._delete_car).pack(
            side="right"
        )

        fields = [
            ("Make:", self._make_var),
            ("Model:", self._model_var),
            ("Year:", self._year_var),
            ("Mileage (km):", self._mileage_var),
            ("Min Rent Days:", self._min_days_var),
            ("Max Rent Days:", self._max_days_var),
            ("Daily Rate ($):", self._rate_var),
            ("Fuel Type:", self._fuel_var),
            ("Eco Score (1-100):", self._eco_var),
        ]
        for label, var in fields:
            row = ttk.Frame(right)
            row.pack(fill="x", pady=2)
            ttk.Label(row, text=label, width=16).pack(side="left")
            ttk.Entry(row, textvariable=var).pack(side="left", fill="x", expand=True)

        cat_row = ttk.Frame(right)
        cat_row.pack(fill="x", pady=2)
        ttk.Label(cat_row, text="Category:", width=16).pack(side="left")
        ttk.Combobox(
            cat_row,
            textvariable=self._cat_var,
            values=[c.value for c in CarCategory],
            state="readonly",
        ).pack(side="left", fill="x", expand=True)

        ttk.Checkbutton(right, text="Available Now", variable=self._avail_var).pack(
            anchor="w", pady=4
        )
        ttk.Checkbutton(right, text="Needs Maintenance", variable=self._maint_var).pack(anchor="w")

        ttk.Button(
            right,
            text="Save Car Record (Add / Update)",
            style="Accent.TButton",
            command=self._save_car,
        ).pack(fill="x", pady=(10, 0))

    def _build_bookings_tab(self, parent: ttk.Frame) -> None:
        top = ttk.Frame(parent)
        top.pack(fill="x", pady=(0, 8))
        ttk.Label(top, text="Filter Status:").pack(side="left", padx=(0, 6))
        ttk.Combobox(
            top,
            textvariable=self._booking_filter_var,
            values=["ALL"] + [s.value for s in BookingStatus],
            state="readonly",
            width=14,
        ).pack(side="left", padx=(0, 8))
        ttk.Button(top, text="Refresh", command=self._refresh_bookings).pack(side="left")

        cols = ("id", "customer", "car", "dates", "total", "status", "comment")
        self._booking_tree = ttk.Treeview(parent, columns=cols, show="headings", height=16)
        for col, label, width in (
            ("id", "ID", 45),
            ("customer", "Customer", 140),
            ("car", "Vehicle", 160),
            ("dates", "Rental Dates", 170),
            ("total", "Total", 85),
            ("status", "Status", 95),
            ("comment", "Admin Notes", 220),
        ):
            self._booking_tree.heading(col, text=label)
            self._booking_tree.column(
                col, width=width, anchor="w" if col in ("customer", "car", "comment") else "center"
            )
        self._booking_tree.pack(fill="both", expand=True, pady=(0, 8))

        btns = ttk.Frame(parent)
        btns.pack(fill="x")
        ttk.Button(
            btns,
            text="Approve Request",
            style="Accent.TButton",
            command=self._approve_booking,
        ).pack(side="left", padx=(0, 8))
        ttk.Button(btns, text="Reject Request", command=self._reject_booking).pack(
            side="left", padx=(0, 8)
        )
        ttk.Button(btns, text="Complete Return (+Mileage)", command=self._complete_booking).pack(
            side="left"
        )

    def _build_telemetry_tab(self, parent: ttk.Frame) -> None:
        self._health_summary_label = ttk.Label(parent, font=("Helvetica", 11, "bold"))
        self._health_summary_label.pack(anchor="w", pady=(0, 8))

        self._alert_tree = ttk.Treeview(
            parent,
            columns=("state", "time", "message"),
            show="headings",
            height=15,
        )
        self._alert_tree.heading("state", text="State")
        self._alert_tree.heading("time", text="Timestamp")
        self._alert_tree.heading("message", text="Telemetry / System Alert")
        self._alert_tree.column("state", width=70, anchor="center")
        self._alert_tree.column("time", width=150, anchor="center")
        self._alert_tree.column("message", width=550, anchor="w")
        self._alert_tree.pack(fill="both", expand=True, pady=(0, 8))

        ttk.Button(parent, text="Mark Alerts Read", command=self._mark_alerts_read).pack(anchor="e")

    def refresh_all(self) -> None:
        """Reload fleet, bookings, and telemetry panels."""
        self._refresh_cars()
        self._refresh_bookings()
        self._refresh_telemetry()

    def _refresh_cars(self) -> None:
        for item in self._car_tree.get_children():
            self._car_tree.delete(item)
        for car in self._ctx.car_service.list_cars(only_available=False):
            telemetry = (
                "SERVICE DUE" if car.needs_maintenance else f"OK ({car.km_until_service():,}km)"
            )
            self._car_tree.insert(
                "",
                "end",
                iid=str(car.car_id),
                values=(
                    car.car_id,
                    f"{car.make} {car.model}",
                    car.year,
                    f"{car.mileage:,}",
                    "Yes" if car.available_now else "No",
                    f"{car.min_rent_period}-{car.max_rent_period}d",
                    f"${car.daily_rate:.2f}",
                    telemetry,
                ),
            )

    def _clear_car_form(self) -> None:
        self._editing_car_id = None
        self._make_var.set("")
        self._model_var.set("")
        self._year_var.set("2024")
        self._mileage_var.set("10000")
        self._min_days_var.set("1")
        self._max_days_var.set("30")
        self._rate_var.set("85.0")
        self._cat_var.set(CarCategory.SEDAN.value)
        self._fuel_var.set("Petrol")
        self._eco_var.set("80")
        self._avail_var.set(True)
        self._maint_var.set(False)

    def _load_selected_car(self, _event: tk.Event[tk.Misc]) -> None:
        sel = self._car_tree.selection()
        if not sel:
            return
        car = self._ctx.car_service.get_car(int(sel[0]))
        self._editing_car_id = car.car_id
        self._make_var.set(car.make)
        self._model_var.set(car.model)
        self._year_var.set(str(car.year))
        self._mileage_var.set(str(car.mileage))
        self._min_days_var.set(str(car.min_rent_period))
        self._max_days_var.set(str(car.max_rent_period))
        self._rate_var.set(str(car.daily_rate))
        self._cat_var.set(car.category.value)
        self._fuel_var.set(car.fuel_type)
        self._eco_var.set(str(car.eco_score))
        self._avail_var.set(car.available_now)
        self._maint_var.set(car.needs_maintenance)

    def _save_car(self) -> None:
        try:
            kwargs = {
                "actor": self._admin,
                "make": self._make_var.get(),
                "model": self._model_var.get(),
                "year": int(self._year_var.get()),
                "mileage": int(self._mileage_var.get()),
                "available_now": self._avail_var.get(),
                "min_rent_period": int(self._min_days_var.get()),
                "max_rent_period": int(self._max_days_var.get()),
                "daily_rate": float(self._rate_var.get()),
                "category": self._cat_var.get(),
                "fuel_type": self._fuel_var.get(),
                "eco_score": int(self._eco_var.get()),
            }
            if self._editing_car_id is None:
                created = self._ctx.car_service.add_car(**kwargs)
                messagebox.showinfo(
                    "Car Added", f"Added {created.display_name} (ID #{created.car_id})."
                )
            else:
                updated = self._ctx.car_service.update_car(
                    car_id=self._editing_car_id,
                    needs_maintenance=self._maint_var.get(),
                    **kwargs,
                )
                messagebox.showinfo("Car Updated", f"Updated {updated.display_name}.")
            self._clear_car_form()
            self.refresh_all()
        except (ValueError, CarRentalError) as exc:
            messagebox.showerror("Save Car Error", str(exc))

    def _delete_car(self) -> None:
        sel = self._car_tree.selection()
        if not sel:
            messagebox.showwarning("Select Car", "Please select a car to delete.")
            return
        car_id = int(sel[0])
        if not messagebox.askyesno("Confirm Delete", f"Delete Car ID #{car_id}?"):
            return
        try:
            self._ctx.car_service.delete_car(self._admin, car_id)
            self._clear_car_form()
            self.refresh_all()
        except CarRentalError as exc:
            messagebox.showerror("Delete Error", str(exc))

    def _complete_maintenance(self) -> None:
        sel = self._car_tree.selection()
        if not sel:
            messagebox.showwarning("Select Car", "Please select a car to mark serviced.")
            return
        try:
            car = self._ctx.innovation_service.complete_maintenance(self._admin, int(sel[0]))
            messagebox.showinfo(
                "Service Recorded",
                (
                    f"{car.display_name} serviced at {car.mileage:,} km "
                    "and returned to available fleet."
                ),
            )
            self.refresh_all()
        except CarRentalError as exc:
            messagebox.showerror("Telemetry Error", str(exc))

    def _refresh_bookings(self) -> None:
        for item in self._booking_tree.get_children():
            self._booking_tree.delete(item)
        raw_filter = self._booking_filter_var.get()
        status_filter = None if raw_filter == "ALL" else BookingStatus(raw_filter)
        for b in self._ctx.booking_service.list_all_bookings(
            self._admin, status_filter=status_filter
        ):
            self._booking_tree.insert(
                "",
                "end",
                iid=str(b.booking_id),
                values=(
                    b.booking_id,
                    b.customer_name,
                    b.car_label,
                    f"{b.start_date.isoformat()} to {b.end_date.isoformat()}",
                    f"${b.total_fee:.2f}",
                    b.status.value,
                    b.admin_comment,
                ),
            )

    def _approve_booking(self) -> None:
        sel = self._booking_tree.selection()
        if not sel:
            messagebox.showwarning("Select Booking", "Please select a pending booking.")
            return
        comment = simpledialog.askstring(
            "Approve Booking",
            "Optional approval note for the customer:",
            initialvalue="Approved — vehicle ready for pickup.",
        )
        if comment is None:
            return
        try:
            b = self._ctx.booking_service.approve_booking(self._admin, int(sel[0]), comment)
            messagebox.showinfo("Approved", f"Booking #{b.booking_id} approved.")
            self.refresh_all()
        except CarRentalError as exc:
            messagebox.showerror("Approval Error", str(exc))

    def _reject_booking(self) -> None:
        sel = self._booking_tree.selection()
        if not sel:
            messagebox.showwarning("Select Booking", "Please select a pending booking.")
            return
        comment = simpledialog.askstring(
            "Reject Booking",
            "Reason for rejecting booking:",
            initialvalue="Vehicle unavailable for requested schedule.",
        )
        if comment is None:
            return
        try:
            b = self._ctx.booking_service.reject_booking(self._admin, int(sel[0]), comment)
            messagebox.showinfo("Rejected", f"Booking #{b.booking_id} rejected.")
            self.refresh_all()
        except CarRentalError as exc:
            messagebox.showerror("Rejection Error", str(exc))

    def _complete_booking(self) -> None:
        sel = self._booking_tree.selection()
        if not sel:
            messagebox.showwarning("Select Booking", "Please select an approved booking.")
            return
        km = simpledialog.askinteger(
            "Complete Rental Return",
            "Enter trip kilometres driven (for IoT odometer telemetry):",
            initialvalue=250,
            minvalue=0,
        )
        if km is None:
            return
        try:
            b = self._ctx.booking_service.complete_booking(
                self._admin, int(sel[0]), trip_mileage_added=km
            )
            messagebox.showinfo("Rental Completed", f"Booking #{b.booking_id} marked COMPLETED.")
            self.refresh_all()
        except CarRentalError as exc:
            messagebox.showerror("Completion Error", str(exc))

    def _refresh_telemetry(self) -> None:
        cars = self._ctx.car_service.list_cars(only_available=False)
        due_count = sum(1 for c in cars if c.needs_maintenance)
        avail_count = sum(1 for c in cars if c.is_bookable())
        self._health_summary_label.configure(
            text=(
                f"Fleet Summary: {len(cars)} total vehicles | "
                f"{avail_count} ready to book | {due_count} requiring maintenance"
            )
        )
        for item in self._alert_tree.get_children():
            self._alert_tree.delete(item)
        for n in self._ctx.innovation_service.get_notifications(self._admin):
            self._alert_tree.insert(
                "",
                "end",
                values=("Read" if n.is_read else "ALERT", n.created_at, n.message),
            )

    def _mark_alerts_read(self) -> None:
        self._ctx.innovation_service.mark_notifications_read(self._admin)
        self._refresh_telemetry()
