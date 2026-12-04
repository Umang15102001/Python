"""Customer dashboard view for car browsing, quoting, booking, recommender, and alerts."""

from __future__ import annotations

import tkinter as tk
from datetime import date, timedelta
from tkinter import messagebox, ttk

from src.app_context import AppContext
from src.config import ADD_ON_DAILY_RATES
from src.exceptions import CarRentalError
from src.models.car import Car
from src.models.enums import CarCategory
from src.models.user import Customer


class CustomerDashboardView(ttk.Frame):
    """Seamless self-service portal for authenticated customers."""

    def __init__(self, parent: tk.Widget, context: AppContext, customer: Customer) -> None:
        super().__init__(parent, padding=12)
        self._ctx = context
        self._customer = customer
        self._selected_car_id: int | None = None

        self._search_var = tk.StringVar()
        self._category_var = tk.StringVar(value="All")
        self._only_avail_var = tk.BooleanVar(value=False)

        today = date.today()
        self._start_date_var = tk.StringVar(value=today.isoformat())
        self._end_date_var = tk.StringVar(value=(today + timedelta(days=2)).isoformat())
        self._license_var = tk.StringVar(value=customer.driver_license)
        self._notes_var = tk.StringVar()
        self._add_on_vars: dict[str, tk.BooleanVar] = {
            name: tk.BooleanVar(value=False) for name in ADD_ON_DAILY_RATES
        }

        self._rec_days_var = tk.StringVar(value="4")
        self._rec_budget_var = tk.StringVar(value="120")
        self._rec_cat_var = tk.StringVar(value="Any")
        self._rec_eco_var = tk.BooleanVar(value=True)

        self._build_ui()
        self.refresh_all()

    def _build_ui(self) -> None:
        self._notebook = ttk.Notebook(self)
        self._notebook.pack(fill="both", expand=True)

        self._browse_tab = ttk.Frame(self._notebook, padding=10)
        self._recommender_tab = ttk.Frame(self._notebook, padding=10)
        self._bookings_tab = ttk.Frame(self._notebook, padding=10)
        self._alerts_tab = ttk.Frame(self._notebook, padding=10)

        self._notebook.add(self._browse_tab, text="  Browse & Book Cars  ")
        self._notebook.add(self._recommender_tab, text="  Smart Recommender  ")
        self._notebook.add(self._bookings_tab, text="  My Bookings  ")
        self._notebook.add(self._alerts_tab, text="  Notifications & Waitlist  ")

        self._build_browse_tab()
        self._build_recommender_tab()
        self._build_bookings_tab()
        self._build_alerts_tab()

    def _build_browse_tab(self) -> None:
        filter_bar = ttk.Frame(self._browse_tab)
        filter_bar.pack(fill="x", pady=(0, 8))

        ttk.Label(filter_bar, text="Search Make/Model:").pack(side="left", padx=(0, 6))
        ttk.Entry(filter_bar, textvariable=self._search_var, width=22).pack(
            side="left", padx=(0, 12)
        )

        ttk.Label(filter_bar, text="Category:").pack(side="left", padx=(0, 6))
        cats = ["All"] + [c.value for c in CarCategory]
        ttk.Combobox(
            filter_bar,
            textvariable=self._category_var,
            values=cats,
            state="readonly",
            width=12,
        ).pack(side="left", padx=(0, 12))

        ttk.Checkbutton(
            filter_bar,
            text="Available Only",
            variable=self._only_avail_var,
            command=self._refresh_cars,
        ).pack(side="left", padx=(0, 12))

        ttk.Button(filter_bar, text="Apply Filter", command=self._refresh_cars).pack(side="left")

        paned = ttk.PanedWindow(self._browse_tab, orient="horizontal")
        paned.pack(fill="both", expand=True)

        left_frame = ttk.Frame(paned)
        right_frame = ttk.Frame(paned, padding=(12, 0, 0, 0))
        paned.add(left_frame, weight=3)
        paned.add(right_frame, weight=2)

        cols = ("id", "vehicle", "year", "category", "mileage", "period", "rate", "status")
        self._car_tree = ttk.Treeview(left_frame, columns=cols, show="headings", height=16)
        headings = {
            "id": ("ID", 40),
            "vehicle": ("Make & Model", 160),
            "year": ("Year", 55),
            "category": ("Category", 80),
            "mileage": ("Mileage (km)", 90),
            "period": ("Min-Max Days", 90),
            "rate": ("Rate/Day", 75),
            "status": ("Status", 120),
        }
        for key, (label, width) in headings.items():
            self._car_tree.heading(key, text=label)
            self._car_tree.column(key, width=width, anchor="center" if key != "vehicle" else "w")

        scroll = ttk.Scrollbar(left_frame, orient="vertical", command=self._car_tree.yview)
        self._car_tree.configure(yscrollcommand=scroll.set)
        self._car_tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self._car_tree.bind("<<TreeviewSelect>>", self._on_car_selected)

        # Right side: Selected car details + Booking form
        self._detail_label = ttk.Label(
            right_frame,
            text="Select a vehicle from the list to view details and book.",
            wraplength=340,
            justify="left",
            font=("Helvetica", 10, "bold"),
        )
        self._detail_label.pack(anchor="w", pady=(0, 10))

        form = ttk.LabelFrame(right_frame, text="Rental Booking & Fee Calculator", padding=10)
        form.pack(fill="x")

        ttk.Label(form, text="Start Date (YYYY-MM-DD):").pack(anchor="w")
        ttk.Entry(form, textvariable=self._start_date_var).pack(fill="x", pady=(0, 6))

        ttk.Label(form, text="End Date (YYYY-MM-DD):").pack(anchor="w")
        ttk.Entry(form, textvariable=self._end_date_var).pack(fill="x", pady=(0, 6))

        ttk.Label(form, text="Driver License Number:").pack(anchor="w")
        ttk.Entry(form, textvariable=self._license_var).pack(fill="x", pady=(0, 6))

        ttk.Label(form, text="Pickup Notes (optional):").pack(anchor="w")
        ttk.Entry(form, textvariable=self._notes_var).pack(fill="x", pady=(0, 6))

        ttk.Label(form, text="Optional Add-Ons:").pack(anchor="w", pady=(4, 2))
        for name, rate in ADD_ON_DAILY_RATES.items():
            ttk.Checkbutton(
                form,
                text=f"{name} (+${rate:.0f}/day)",
                variable=self._add_on_vars[name],
            ).pack(anchor="w")

        btn_bar = ttk.Frame(form)
        btn_bar.pack(fill="x", pady=(10, 6))
        ttk.Button(btn_bar, text="Calculate Quote", command=self._calculate_quote).pack(
            side="left", expand=True, fill="x", padx=(0, 4)
        )
        ttk.Button(
            btn_bar,
            text="Confirm Booking",
            style="Accent.TButton",
            command=self._submit_booking,
        ).pack(side="left", expand=True, fill="x", padx=(4, 0))

        ttk.Button(
            form,
            text="Join Waitlist (For Unavailable Cars)",
            command=self._join_waitlist,
        ).pack(fill="x", pady=(2, 6))

        self._quote_text = tk.Text(right_frame, height=8, wrap="word", state="disabled")
        self._quote_text.pack(fill="both", expand=True, pady=(8, 0))

    def _build_recommender_tab(self) -> None:
        controls = ttk.LabelFrame(
            self._recommender_tab,
            text="Smart Eco & Budget Vehicle Recommender",
            padding=12,
        )
        controls.pack(fill="x", pady=(0, 10))

        row = ttk.Frame(controls)
        row.pack(fill="x")

        ttk.Label(row, text="Trip Days:").pack(side="left", padx=(0, 4))
        ttk.Entry(row, textvariable=self._rec_days_var, width=6).pack(side="left", padx=(0, 14))

        ttk.Label(row, text="Max Daily Budget ($):").pack(side="left", padx=(0, 4))
        ttk.Entry(row, textvariable=self._rec_budget_var, width=8).pack(side="left", padx=(0, 14))

        ttk.Label(row, text="Preferred Category:").pack(side="left", padx=(0, 4))
        ttk.Combobox(
            row,
            textvariable=self._rec_cat_var,
            values=["Any"] + [c.value for c in CarCategory],
            state="readonly",
            width=12,
        ).pack(side="left", padx=(0, 14))

        ttk.Checkbutton(row, text="Prioritize Eco-Score", variable=self._rec_eco_var).pack(
            side="left", padx=(0, 14)
        )
        ttk.Button(
            row,
            text="Find Best Matches",
            style="Accent.TButton",
            command=self._run_recommender,
        ).pack(side="left")

        cols = ("id", "vehicle", "score", "rate", "eco", "rationale")
        self._rec_tree = ttk.Treeview(
            self._recommender_tab, columns=cols, show="headings", height=14
        )
        for col, label, width in (
            ("id", "Car ID", 60),
            ("vehicle", "Vehicle", 180),
            ("score", "Match Score", 90),
            ("rate", "Daily Rate", 90),
            ("eco", "Eco-Score", 85),
            ("rationale", "Why Recommended", 360),
        ):
            self._rec_tree.heading(col, text=label)
            self._rec_tree.column(
                col, width=width, anchor="w" if col in ("vehicle", "rationale") else "center"
            )
        self._rec_tree.pack(fill="both", expand=True, pady=(0, 8))

        ttk.Button(
            self._recommender_tab,
            text="Select Highlighted Recommendation for Booking",
            command=self._use_recommended_car,
        ).pack(anchor="e")

    def _build_bookings_tab(self) -> None:
        cols = ("id", "car", "dates", "days", "total", "status", "comment")
        self._booking_tree = ttk.Treeview(
            self._bookings_tab, columns=cols, show="headings", height=16
        )
        for col, label, width in (
            ("id", "Booking #", 75),
            ("car", "Vehicle", 180),
            ("dates", "Rental Dates", 170),
            ("days", "Days", 55),
            ("total", "Total Fee", 90),
            ("status", "Status", 95),
            ("comment", "Admin Notes", 250),
        ):
            self._booking_tree.heading(col, text=label)
            self._booking_tree.column(
                col, width=width, anchor="w" if col in ("car", "comment") else "center"
            )
        self._booking_tree.pack(fill="both", expand=True, pady=(0, 8))

        btn_row = ttk.Frame(self._bookings_tab)
        btn_row.pack(fill="x")
        ttk.Button(btn_row, text="Refresh Bookings", command=self._refresh_bookings).pack(
            side="left"
        )
        ttk.Button(
            btn_row,
            text="Cancel Selected Pending Booking",
            command=self._cancel_selected_booking,
        ).pack(side="right")

    def _build_alerts_tab(self) -> None:
        paned = ttk.PanedWindow(self._alerts_tab, orient="horizontal")
        paned.pack(fill="both", expand=True)

        notif_frame = ttk.LabelFrame(paned, text="Notifications Inbox (Observer Alerts)", padding=8)
        wait_frame = ttk.LabelFrame(paned, text="My Watched Vehicles (Waitlist)", padding=8)
        paned.add(notif_frame, weight=2)
        paned.add(wait_frame, weight=1)

        self._notif_tree = ttk.Treeview(
            notif_frame,
            columns=("state", "time", "message"),
            show="headings",
            height=14,
        )
        self._notif_tree.heading("state", text="State")
        self._notif_tree.heading("time", text="Timestamp")
        self._notif_tree.heading("message", text="Message")
        self._notif_tree.column("state", width=70, anchor="center")
        self._notif_tree.column("time", width=140, anchor="center")
        self._notif_tree.column("message", width=380, anchor="w")
        self._notif_tree.pack(fill="both", expand=True, pady=(0, 6))

        ttk.Button(
            notif_frame,
            text="Mark All Notifications Read",
            command=self._mark_notifications_read,
        ).pack(anchor="e")

        self._wait_tree = ttk.Treeview(
            wait_frame,
            columns=("car_id", "car", "added"),
            show="headings",
            height=14,
        )
        self._wait_tree.heading("car_id", text="Car ID")
        self._wait_tree.heading("car", text="Vehicle")
        self._wait_tree.heading("added", text="Watching Since")
        self._wait_tree.column("car_id", width=55, anchor="center")
        self._wait_tree.column("car", width=170, anchor="w")
        self._wait_tree.column("added", width=130, anchor="center")
        self._wait_tree.pack(fill="both", expand=True)

    def refresh_all(self) -> None:
        """Reload fleet, bookings, notifications, and waitlist panels."""
        self._refresh_cars()
        self._refresh_bookings()
        self._refresh_alerts()

    def _refresh_cars(self) -> None:
        for item in self._car_tree.get_children():
            self._car_tree.delete(item)
        cars = self._ctx.car_service.list_cars(
            only_available=self._only_avail_var.get(),
            category=self._category_var.get(),
            query=self._search_var.get(),
        )
        for car in cars:
            status = self._format_car_status(car)
            self._car_tree.insert(
                "",
                "end",
                iid=str(car.car_id),
                values=(
                    car.car_id,
                    f"{car.make} {car.model}",
                    car.year,
                    car.category.value,
                    f"{car.mileage:,}",
                    f"{car.min_rent_period}-{car.max_rent_period}d",
                    f"${car.daily_rate:.2f}",
                    status,
                ),
            )

    @staticmethod
    def _format_car_status(car: Car) -> str:
        if car.needs_maintenance:
            return "Maintenance Due"
        return "Available" if car.available_now else "Unavailable"

    def _on_car_selected(self, _event: tk.Event[tk.Misc]) -> None:
        selection = self._car_tree.selection()
        if not selection:
            return
        car_id = int(selection[0])
        self._selected_car_id = car_id
        car = self._ctx.car_service.get_car(car_id)
        self._detail_label.configure(
            text=(
                f"#{car.car_id}: {car.display_name} ({car.category.value}, {car.fuel_type})\n"
                f"Rate: ${car.daily_rate:.2f}/day | Mileage: {car.mileage:,} km | "
                f"Eco-Score: {car.eco_score}/100\n"
                f"Allowed Duration: {car.min_rent_period}–{car.max_rent_period} days | "
                f"Status: {self._format_car_status(car)}"
            )
        )

    def _parse_dates(self) -> tuple[date, date]:
        try:
            start = date.fromisoformat(self._start_date_var.get().strip())
            end = date.fromisoformat(self._end_date_var.get().strip())
        except ValueError as exc:
            raise CarRentalError("Dates must use YYYY-MM-DD format.") from exc
        return start, end

    def _selected_add_ons(self) -> list[str]:
        return [name for name, var in self._add_on_vars.items() if var.get()]

    def _set_quote_display(self, text: str) -> None:
        self._quote_text.configure(state="normal")
        self._quote_text.delete("1.0", "end")
        self._quote_text.insert("1.0", text)
        self._quote_text.configure(state="disabled")

    def _calculate_quote(self) -> None:
        if self._selected_car_id is None:
            messagebox.showwarning("Select Car", "Please select a vehicle first.")
            return
        try:
            start, end = self._parse_dates()
            fb = self._ctx.booking_service.calculate_quote(
                self._customer,
                self._selected_car_id,
                start,
                end,
                self._selected_add_ons(),
            )
            lines = [
                f"Duration: {fb.duration_days} day(s)",
                *fb.notes,
                f"TOTAL: ${fb.total_fee:.2f}",
            ]
            self._set_quote_display("\n".join(lines))
        except CarRentalError as exc:
            messagebox.showerror("Quote Error", str(exc))

    def _submit_booking(self) -> None:
        if self._selected_car_id is None:
            messagebox.showwarning("Select Car", "Please select a vehicle to book.")
            return
        try:
            start, end = self._parse_dates()
            booking = self._ctx.booking_service.create_booking(
                customer=self._customer,
                car_id=self._selected_car_id,
                start_date=start,
                end_date=end,
                driver_license=self._license_var.get(),
                pickup_notes=self._notes_var.get(),
                add_ons=self._selected_add_ons(),
            )
            self._calculate_quote()
            messagebox.showinfo(
                "Booking Submitted",
                f"Booking #{booking.booking_id} submitted (Status: {booking.status.value}).\n"
                f"Estimated Total: ${booking.total_fee:.2f}",
            )
            self.refresh_all()
        except CarRentalError as exc:
            messagebox.showerror("Booking Error", str(exc))

    def _join_waitlist(self) -> None:
        if self._selected_car_id is None:
            messagebox.showwarning("Select Car", "Please select a vehicle first.")
            return
        try:
            entry = self._ctx.innovation_service.join_waitlist(
                self._customer, self._selected_car_id
            )
            messagebox.showinfo(
                "Waitlist Joined",
                f"You will be notified automatically when {entry.car_label} becomes available.",
            )
            self._refresh_alerts()
        except CarRentalError as exc:
            messagebox.showerror("Waitlist Error", str(exc))

    def _run_recommender(self) -> None:
        for item in self._rec_tree.get_children():
            self._rec_tree.delete(item)
        try:
            days = int(self._rec_days_var.get())
            budget = float(self._rec_budget_var.get())
            matches = self._ctx.innovation_service.recommend_cars(
                customer=self._customer,
                trip_days=days,
                max_daily_budget=budget,
                preferred_category=self._rec_cat_var.get(),
                prioritize_eco=self._rec_eco_var.get(),
            )
            for m in matches:
                self._rec_tree.insert(
                    "",
                    "end",
                    iid=str(m.car.car_id),
                    values=(
                        m.car.car_id,
                        m.car.display_name,
                        f"{m.match_score:.1f}/100",
                        f"${m.car.daily_rate:.2f}",
                        f"{m.car.eco_score}/100",
                        m.rationale,
                    ),
                )
            if not matches:
                messagebox.showinfo(
                    "No Matches",
                    "No currently available vehicles matched your trip days and budget.",
                )
        except (ValueError, CarRentalError) as exc:
            messagebox.showerror("Recommender Error", str(exc))

    def _use_recommended_car(self) -> None:
        sel = self._rec_tree.selection()
        if not sel:
            messagebox.showwarning("Select Recommendation", "Please highlight a recommended car.")
            return
        car_id = str(sel[0])
        self._only_avail_var.set(False)
        self._category_var.set("All")
        self._search_var.set("")
        self._refresh_cars()
        if self._car_tree.exists(car_id):
            self._car_tree.selection_set(car_id)
            self._car_tree.see(car_id)
            self._on_car_selected(None)  # type: ignore[arg-type]
            self._notebook.select(self._browse_tab)

    def _refresh_bookings(self) -> None:
        for item in self._booking_tree.get_children():
            self._booking_tree.delete(item)
        for b in self._ctx.booking_service.list_customer_bookings(self._customer):
            self._booking_tree.insert(
                "",
                "end",
                iid=str(b.booking_id),
                values=(
                    b.booking_id,
                    b.car_label,
                    f"{b.start_date.isoformat()} to {b.end_date.isoformat()}",
                    b.duration_days,
                    f"${b.total_fee:.2f}",
                    b.status.value,
                    b.admin_comment,
                ),
            )

    def _cancel_selected_booking(self) -> None:
        sel = self._booking_tree.selection()
        if not sel:
            messagebox.showwarning("Select Booking", "Please select a booking to cancel.")
            return
        try:
            booking_id = int(sel[0])
            self._ctx.booking_service.cancel_booking(self._customer, booking_id)
            messagebox.showinfo("Booking Cancelled", f"Booking #{booking_id} was cancelled.")
            self.refresh_all()
        except CarRentalError as exc:
            messagebox.showerror("Cancel Failed", str(exc))

    def _refresh_alerts(self) -> None:
        for item in self._notif_tree.get_children():
            self._notif_tree.delete(item)
        for n in self._ctx.innovation_service.get_notifications(self._customer):
            self._notif_tree.insert(
                "",
                "end",
                values=("Read" if n.is_read else "NEW", n.created_at, n.message),
            )

        for item in self._wait_tree.get_children():
            self._wait_tree.delete(item)
        for w in self._ctx.innovation_service.list_waitlist(self._customer):
            self._wait_tree.insert("", "end", values=(w.car_id, w.car_label, w.created_at))

    def _mark_notifications_read(self) -> None:
        self._ctx.innovation_service.mark_notifications_read(self._customer)
        self._refresh_alerts()
