# DriveSmart Pro — Object-Oriented Car Rental System

**Programme:** Master of Software Engineering  
**Course:** MSE800 Professional Software Engineering (Level 8, 30 Credits)  
**Assessment:** Assignment 1 — Object-Oriented Programming Assignment  

---

## 1. System Overview

**DriveSmart Pro** is a modular, layered Object-Oriented Car Rental System engineered in Python 3 with an interactive **Tkinter Desktop GUI** and an embedded **SQLite** database. It streamlines vehicle fleet administration and customer rental workflows while eliminating manual paperwork errors.

### Key Capabilities
- **User Management & RBAC (`User`, `Customer`, `Admin`)**: Salted PBKDF2-HMAC-SHA256 authentication, customer self-registration, and strict role-based permission checks separating Customer and Admin actions.
- **Car Management (`CarService`, `CarRepository`)**: Persistent SQLite database storing `ID`, `make`, `model`, `year`, `mileage`, `available_now`, `min_rent_period`, `max_rent_period`, `daily_rate`, `category`, `fuel_type`, `eco_score`, and telemetry service thresholds. Admins can add, update, and delete car records safely.
- **Rental Booking & Dynamic Pricing (`BookingService`, `PricingStrategy`)**: Customers can filter/inspect available cars, select rental dates, choose optional add-ons, preview itemized fee calculations (base rate, weekend demand surge, multi-day & loyalty discounts, GST), and submit reservations.
- **Rental Management**: Admins review pending requests, approve or reject bookings with comments, and complete vehicle returns.
- **Innovative Features (Task 2)**:
  1. **Smart Eco & Budget Vehicle Recommender**: Ranks bookable vehicles by trip-duration fit, daily budget efficiency, category match, and sustainability `eco_score`.
  2. **IoT-Simulated Odometer Telemetry & Predictive Maintenance**: Automatically flags vehicles due for scheduled maintenance upon crossing `service_interval_km` and alerts Admins via the Observer event bus.
  3. **Smart Waitlist & Event Notifications (`RentalEventBus`)**: Customers can watch unavailable vehicles and receive automatic alerts when bookings are approved/rejected or a watched car returns to service.

---

## 2. Configuration & Installation Guide (For Users & Programmers)

### Option A: Running the Release Build Executable (End Users)
1. Extract `Release_Build.zip`.
2. On **macOS**, double-click `DriveSmartPro_CarRental.app` (if Gatekeeper prompts on an unsigned local build, right-click → **Open** → **Open**).
3. The application automatically initializes its SQLite database at `~/.drivesmart_car_rental/car_rental.db` and seeds demo Customer, Admin, and Fleet records on first launch.

### Option B: Running from Source (Programmers / Cross-Platform)
1. **Prerequisites**: Python **3.11 or higher** with `tkinter` support (bundled with standard macOS/Windows Python installers; on Debian/Ubuntu run `sudo apt install python3-tk`).
2. **Navigate to the project root**:
   ```bash
   cd car_rental_system
   ```
3. **Create and activate a virtual environment**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate        # macOS / Linux
   # .venv\Scripts\activate         # Windows PowerShell
   ```
4. **Install development, test, and build dependencies** (the core runtime uses only the Python Standard Library):
   ```bash
   pip install -r requirements.txt
   ```
5. **Launch the application**:
   ```bash
   python -m src.main
   ```
6. **Run the automated test suite & linter**:
   ```bash
   pytest -v --cov=src --cov-report=term-missing
   ruff check src tests
   ruff format --check src tests
   ```
7. **Rebuild the Release Executable**:
   ```bash
   python scripts/build_release.py
   ```
   This outputs `submission/Release_Build.zip`.

---

## 3. Step-by-Step Operating Guide

### Demo Accounts (Pre-seeded on First Launch)
| Role | Username | Password | Privileges |
| :--- | :--- | :--- | :--- |
| **Customer** | `customer` | `CustomerPass123!` | Browse fleet, get quotes, create/cancel bookings, use Recommender, join Waitlist |
| **Admin** | `admin` | `AdminPassword123!` | Add/Update/Delete cars, Approve/Reject/Complete bookings, resolve maintenance alerts |

*(The login screen also includes **Fill Demo Customer** and **Fill Demo Admin** shortcut buttons.)*

### Customer Workflow
1. **Sign In or Register**: Sign in with an existing account or open the **Create Customer Account** tab to register a new customer profile.
2. **Browse & Book Cars**: Filter by make/model, category, or availability. Select a car to inspect its full details, enter `Start Date` / `End Date` (`YYYY-MM-DD`), enter your Driver License number, select any add-ons, click **Calculate Quote** to review the itemized `FeeBreakdown`, and click **Confirm Booking**.
3. **Smart Recommender**: Enter your trip duration, maximum daily budget, and preferred category, then click **Find Best Matches** to view scored recommendations and transfer a match straight to booking.
4. **My Bookings & Alerts**: Track `PENDING` / `APPROVED` / `REJECTED` / `COMPLETED` bookings, cancel `PENDING` bookings if needed, join waitlists on unavailable vehicles, and view Observer notifications.

### Administrator Workflow
1. **Fleet Management (Cars)**: Add new vehicles, select an existing row to edit attributes or availability, delete vehicles (blocked safely if active `APPROVED` bookings exist), or click **Complete Service** to clear a telemetry maintenance flag.
2. **Rental Booking Requests**: Filter requests (e.g., `PENDING`), then click **Approve Request**, **Reject Request** (with reason), or **Complete Return (+Mileage)** to log return odometer kilometres and award customer loyalty points.
3. **Telemetry & Admin Alerts**: Review real-time fleet health summary and automated IoT maintenance alerts.

---

## 4. Project File Inventory & Purpose

| File / Directory | Purpose in System Architecture |
| :--- | :--- |
| `src/main.py` | Application entry point initializing `AppContext` and launching the Tkinter GUI event loop. |
| `src/app_context.py` | Dependency-injection container wiring the Singleton DB, EventBus observers, repositories, and services. |
| `src/config.py` | Centralized constants (fee rates, tax, maintenance thresholds, PBKDF2 iterations, OS-aware DB path). |
| `src/exceptions.py` | Domain exception hierarchy (`AuthenticationError`, `AuthorizationError`, `ValidationError`, `NotFoundError`, `ConflictError`). |
| `src/models/enums.py` | `StrEnum` definitions for `UserRole`, `BookingStatus`, `CarCategory`, and `EventType`. |
| `src/models/user.py` | Abstract `User` base class plus `Customer` and `Admin` subclasses with encapsulated attributes and RBAC permissions. |
| `src/models/car.py` | `Car` entity encapsulating all required vehicle fields, rent-period validation, and telemetry service checks. |
| `src/models/booking.py` | `Booking` entity and immutable `FeeBreakdown` value object. |
| `src/models/notification.py` | `Notification` and `WaitlistEntry` dataclasses used by Observer notifications. |
| `src/patterns/db_manager.py` | **Singleton** thread-safe SQLite connection manager, performance indexes, and schema migration registry. |
| `src/patterns/user_factory.py` | **Factory Method** (`UserCreator`, `CustomerCreator`, `AdminCreator`, `UserFactory`) decoupling user instantiation by role. |
| `src/patterns/observer.py` | **Observer** (`RentalEventBus` + `CustomerNotificationObserver`, `WaitlistNotificationObserver`, `FleetMaintenanceObserver`). |
| `src/patterns/pricing_strategy.py` | **Strategy** (`PricingStrategy` interface, `StandardPricingStrategy`, `SmartDynamicPricingStrategy`). |
| `src/repositories/base_repository.py` | Shared repository base providing access to the Singleton SQLite connection. |
| `src/repositories/user_repository.py` | SQLite persistence and `UserFactory`-backed hydration for `Customer` and `Admin` records. |
| `src/repositories/car_repository.py` | CRUD operations and indexed dynamic filtering queries for `Car` records. |
| `src/repositories/booking_repository.py` | Booking persistence, joined display queries, and date-range overlap conflict detection. |
| `src/repositories/notification_repository.py` | Persistence for user notifications and vehicle waitlist entries. |
| `src/services/auth_service.py` | Registration, salted PBKDF2-HMAC-SHA256 verification, login, and RBAC permission guards. |
| `src/services/car_service.py` | Admin car CRUD, active-booking delete protection, customer browsing, and telemetry/waitlist triggers. |
| `src/services/booking_service.py` | Quote generation, booking validation, admin approve/reject/complete workflows, and loyalty point awards. |
| `src/services/innovation_service.py` | Smart eco/budget recommender, waitlist subscription, and maintenance resolution workflows. |
| `src/services/seed_service.py` | Idempotent first-run database seeder creating demo users and 6 realistic fleet vehicles. |
| `src/ui/app_ui.py` | Main window shell coordinating session state, top status bar, and role-specific dashboards. |
| `src/ui/auth_view.py` | Sign In and Customer Registration Tkinter views with demo credential quick-fill buttons. |
| `src/ui/customer_view.py` | Customer portal (Browse & Book, Smart Recommender, My Bookings, Notifications & Waitlist). |
| `src/ui/admin_view.py` | Admin portal (Fleet Management CRUD, Booking Approvals/Returns, Telemetry & Admin Alerts). |
| `tests/conftest.py` | Pytest fixtures providing isolated in-memory SQLite `AppContext` instances per test. |
| `tests/test_auth_service.py` | Unit/integration tests for registration, login, password hashing, and RBAC enforcement. |
| `tests/test_car_service.py` | Tests for admin car CRUD, rent-period validation, search filters, and delete protection. |
| `tests/test_booking_service.py` | Tests for booking creation, overlap prevention, approval/rejection, cancellation, and completion. |
| `tests/test_pricing_and_patterns.py` | Tests verifying Singleton, Factory Method, Seeder, and Pricing Strategy calculations. |
| `tests/test_innovation_service.py` | Tests verifying Smart Recommender ranking, IoT telemetry alerts, and waitlist notifications. |
| `scripts/build_release.py` | Automated PyInstaller packager producing `submission/Release_Build.zip`. |
| `scripts/prepare_submission.py` | Copies clean project source, tests, scripts, and docs into `submission/Source_Code/`. |
| `docs/diagrams.py` & `docs/diagrams/` | Generates vector-sharp SVG architectural, Use Case, Class, and Sequence UML diagrams. |
| `docs/generate_docs.py` | Compiles `ReadMe.pdf`, `Design_and_Architecture.pdf`, and `Maintenance_and_Support.pdf`. |
| `pyproject.toml` / `requirements.txt` | Project metadata, Ruff lint/formatting rules, Pytest config, and package dependencies. |
| `LICENSE` | Full text of the MIT License. |

---

## 5. Licensing Terms

This project is released under the **MIT License** (see [LICENSE](./LICENSE)).  
Permission is granted, free of charge, to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, subject to preserving the copyright and permission notices, provided "AS IS" without warranty.

---

## 6. Known Bugs, Issues & Limitations

1. **Single-Desktop Local Persistence**: SQLite runs locally on the host machine (`~/.drivesmart_car_rental/car_rental.db` for the release executable). Multi-branch real-time synchronization requires migrating to a centralized client-server database (e.g., PostgreSQL) as outlined in `Maintenance_and_Support.pdf`.
2. **Date Input Format**: Rental `Start Date` and `End Date` fields require ISO format (`YYYY-MM-DD`); an invalid format raises a clear validation dialog rather than providing a visual calendar pop-up widget (intentionally avoided to eliminate third-party Tkinter binary dependencies in the standalone executable).
3. **macOS Gatekeeper Notice on Unsigned Release Binary**: Because the release build is locally compiled without an Apple Developer notarization certificate, first-time execution on another macOS machine may require right-click → **Open** to bypass Gatekeeper.
4. **Simulated IoT Telemetry**: Odometer progression is captured at rental return rather than streamed from live OBD-II hardware sensors.

---

## 7. Credits

- **Developer:** Janvi Ramani
- **Programme:** Master of Software Engineering — Yoobee College of Creative Innovation
- **Course:** MSE800 Professional Software Engineering (Level 8)
- **Technologies Used:** Python 3.14, Tkinter (`ttk`), SQLite 3, Pytest, Ruff, PyInstaller
