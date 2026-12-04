"""Compile ReadMe, Design & Architecture, and Maintenance & Support PDFs via Chrome Headless."""

from __future__ import annotations

import html
import subprocess
from pathlib import Path

from docs.diagrams import generate_all_diagrams

CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

COMMON_CSS = """
@page { size: A4; margin: 18mm 16mm 18mm 16mm; }
body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  color: #1e293b;
  line-height: 1.52;
  font-size: 10.5pt;
  margin: 0;
}
.cover {
  border-top: 6px solid #1d4ed8;
  padding: 26px 24px 20px 24px;
  background: #f8fafc;
  border-radius: 6px;
  margin-bottom: 22px;
}
.cover .badge {
  display: inline-block;
  background: #dbeafe;
  color: #1e40af;
  font-weight: 700;
  font-size: 9pt;
  padding: 4px 10px;
  border-radius: 999px;
  margin-bottom: 10px;
}
.cover h1 { margin: 0 0 8px 0; font-size: 21pt; color: #0f172a; }
.cover p { margin: 3px 0; color: #475569; font-size: 10pt; }
h2 {
  color: #1e3a8a;
  border-bottom: 2px solid #cbd5e1;
  padding-bottom: 4px;
  margin-top: 22px;
  font-size: 14pt;
  page-break-after: avoid;
}
h3 { color: #0f766e; margin-top: 14px; font-size: 11.5pt; page-break-after: avoid; }
table {
  width: 100%;
  border-collapse: collapse;
  margin: 12px 0;
  font-size: 9.5pt;
}
th, td { border: 1px solid #cbd5e1; padding: 7px 9px; text-align: left; vertical-align: top; }
th { background: #eff6ff; color: #1e3a8a; font-weight: 700; }
tr:nth-child(even) td { background: #f8fafc; }
code {
  background: #f1f5f9;
  padding: 1px 5px;
  border-radius: 4px;
  font-family: "SFMono-Regular", Menlo, Consolas, monospace;
  font-size: 9pt;
  color: #0f172a;
}
pre {
  background: #0f172a;
  color: #e2e8f0;
  padding: 10px 12px;
  border-radius: 6px;
  font-size: 8.8pt;
  overflow-x: auto;
}
.callout {
  background: #f0fdfa;
  border-left: 4px solid #0d9488;
  padding: 10px 14px;
  margin: 12px 0;
  border-radius: 0 6px 6px 0;
}
.diagram-card {
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  padding: 10px;
  margin: 14px 0;
  background: #ffffff;
  page-break-inside: avoid;
  text-align: center;
}
.diagram-card svg { max-width: 100%; height: auto; }
.caption { font-size: 9pt; color: #475569; margin-top: 6px; font-style: italic; }
.page-break { page-break-before: always; }
ul, ol { margin: 6px 0 10px 0; padding-left: 22px; }
li { margin-bottom: 4px; }
"""


def _wrap_html(title: str, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>{html.escape(title)}</title>
<style>{COMMON_CSS}</style>
</head>
<body>
{body}
</body>
</html>
"""


def _render_pdf(html_path: Path, pdf_path: Path) -> None:
    subprocess.run(
        [
            CHROME_BIN,
            "--headless",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path}",
            html_path.as_uri(),
        ],
        check=True,
    )


def build_design_and_architecture_html(diagrams_dir: Path) -> str:
    """Construct Task 1 Design & Architecture + Task 2 Innovation documentation HTML."""
    arch_svg = (diagrams_dir / "architecture_diagram.svg").read_text(encoding="utf-8")
    use_case_svg = (diagrams_dir / "use_case_diagram.svg").read_text(encoding="utf-8")
    class_svg = (diagrams_dir / "class_diagram.svg").read_text(encoding="utf-8")
    seq_svg = (diagrams_dir / "sequence_diagram.svg").read_text(encoding="utf-8")

    body = f"""
<div class="cover">
  <div class="badge">MSE800 PROFESSIONAL SOFTWARE ENGINEERING — TASK 1 &amp; TASK 2</div>
  <h1>Design, Architecture &amp; Innovative Solutions</h1>
  <p><strong>System:</strong> DriveSmart Pro — Object-Oriented Car Rental System (v1.0.0)</p>
  <p><strong>Programme:</strong> Master of Software Engineering (Level 8) | Yoobee College of Creative Innovation</p>
  <p><strong>Author:</strong> Janvi Ramani | <strong>Learning Outcomes:</strong> LO1 (GPO1), LO2 (GPO4)</p>
</div>

<h2>1. High-Level Architectural Overview</h2>
<p>
  <strong>DriveSmart Pro</strong> adopts a <strong>Four-Layer Object-Oriented Architecture</strong>
  (Presentation, Business Service, Repository, and Singleton Persistence) enriched with an
  <strong>Event-Driven Observer Bus</strong>. Separating concerns into distinct layers eliminates
  coupling between Tkinter UI widgets, business rules, and SQLite persistence, directly fulfilling
  modularity, testability, and maintainability goals.
</p>

<div class="diagram-card">
  {arch_svg}
  <div class="caption">Figure 1: High-Level Layered &amp; Pattern-Driven Architectural Diagram of DriveSmart Pro</div>
</div>

<h3>Component Interaction Walkthrough</h3>
<ol>
  <li><strong>Application Bootstrapper (<code>src/app_context.py</code>)</strong>: Instantiates the <code>DatabaseManager</code> Singleton, wires repositories, registers three concrete observers onto <code>RentalEventBus</code>, and injects services into the Tkinter shell.</li>
  <li><strong>Presentation Layer (<code>src/ui/</code>)</strong>: <code>CarRentalApp</code> coordinates <code>AuthView</code>, <code>CustomerDashboardView</code>, and <code>AdminDashboardView</code>. Views perform zero SQL queries and delegate all actions to service methods, catching domain exceptions (<code>src/exceptions.py</code>) to display user-friendly dialogs.</li>
  <li><strong>Business Service Layer (<code>src/services/</code>)</strong>: <code>AuthService</code> enforces PBKDF2-HMAC-SHA256 authentication and RBAC capability checks; <code>CarService</code> manages fleet CRUD; <code>BookingService</code> validates rental bounds, checks schedule overlaps, invokes <code>PricingStrategy</code>, and executes admin approve/reject/return workflows; <code>InnovationService</code> powers the Smart Recommender, telemetry service resets, and waitlist notifications.</li>
  <li><strong>Repository &amp; Persistence Layer (<code>src/repositories/</code> &amp; <code>DatabaseManager</code>)</strong>: Repositories encapsulate parameterized SQLite queries and hydrate pure Python domain entities (<code>User</code>, <code>Car</code>, <code>Booking</code>, <code>Notification</code>). Database indexes on availability, car dates, customer IDs, and unread notifications ensure O(log n) lookup scalability.</li>
</ol>

<h2>2. Applied Object-Oriented Design Patterns</h2>
<table>
  <thead>
    <tr><th>Design Pattern</th><th>Implementation</th><th>Architectural Purpose &amp; Benefit</th></tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Singleton</strong></td>
      <td><code>DatabaseManager</code><br/>(<code>src/patterns/db_manager.py</code>)</td>
      <td>Guarantees a single thread-safe SQLite connection pool (using double-checked locking), enforces <code>PRAGMA foreign_keys = ON</code> and WAL mode, and runs versioned schema migrations once at startup.</td>
    </tr>
    <tr>
      <td><strong>Factory Method</strong></td>
      <td><code>UserCreator</code>, <code>CustomerCreator</code>, <code>AdminCreator</code>, <code>UserFactory</code><br/>(<code>src/patterns/user_factory.py</code>)</td>
      <td>Decouples role-specific subclass instantiation (<code>Customer</code> vs <code>Admin</code>) from <code>AuthService</code> and <code>UserRepository</code>, enabling new roles (e.g., <code>FleetTechnician</code>) without modifying caller code (Open/Closed Principle).</td>
    </tr>
    <tr>
      <td><strong>Observer</strong></td>
      <td><code>RentalEventBus</code> &amp; <code>EventObserver</code> subclasses<br/>(<code>src/patterns/observer.py</code>)</td>
      <td>Decouples booking state changes and odometer telemetry events from customer alerts (<code>CustomerNotificationObserver</code>), waitlist notifications (<code>WaitlistNotificationObserver</code>), and admin service warnings (<code>FleetMaintenanceObserver</code>).</td>
    </tr>
    <tr>
      <td><strong>Strategy</strong></td>
      <td><code>PricingStrategy</code>, <code>StandardPricingStrategy</code>, <code>SmartDynamicPricingStrategy</code><br/>(<code>src/patterns/pricing_strategy.py</code>)</td>
      <td>Encapsulates interchangeable rental fee algorithms (weekend surge, add-ons, multi-day 10% discount, loyalty 5% discount, 15% GST) behind a uniform interface injected into <code>BookingService</code>.</td>
    </tr>
  </tbody>
</table>

<div class="page-break"></div>
<h2>3. UML Use Case Diagram</h2>
<p>
  The Use Case Diagram models all interactions across <strong>Customer</strong>, <strong>Administrator</strong>,
  and the automated <strong>EventBus / Telemetry</strong> subsystem, covering all four core requirements
  (User Management, Car Management, Rental Booking, Rental Management) plus the innovative enhancements.
</p>
<div class="diagram-card">
  {use_case_svg}
  <div class="caption">Figure 2: UML 2.5 Use Case Diagram showing Customer, Administrator, and Telemetry interactions</div>
</div>

<div class="page-break"></div>
<h2>4. UML Class Diagram</h2>
<p>
  The Class Diagram details encapsulation (protected/private fields exposed via validated properties),
  inheritance (<code>User &lt;|-- Customer</code>, <code>User &lt;|-- Admin</code>), associations with multiplicities,
  and the four GoF design patterns integrated into the codebase.
</p>
<div class="diagram-card">
  {class_svg}
  <div class="caption">Figure 3: UML 2.5 Class Diagram of Domain Entities, Repositories, Services, and Design Patterns</div>
</div>

<div class="page-break"></div>
<h2>5. UML Sequence Diagram</h2>
<p>
  The Sequence Diagram traces the end-to-end runtime collaboration across Presentation, Service,
  Strategy, Repository, and Observer components for quoting, booking submission, admin approval/rejection,
  and return telemetry processing.
</p>
<div class="diagram-card">
  {seq_svg}
  <div class="caption">Figure 4: UML 2.5 Sequence Diagram for Rental Quote, Booking, Approval &amp; Return Telemetry</div>
</div>

<h2>6. Innovative Solutions &amp; Competitive Advantage (Task 2 — LO2)</h2>
<div class="callout">
  <strong>Proposed Innovation:</strong> <em>DriveSmart Intelligence Suite</em> — an integrated combination of
  <strong>(1) Smart Eco &amp; Budget Vehicle Recommender</strong>, <strong>(2) Dynamic Demand &amp; Loyalty Pricing Engine</strong>,
  <strong>(3) IoT-Simulated Predictive Maintenance Telemetry</strong>, and <strong>(4) Automated Waitlist Alerts</strong>.
</div>

<h3>Addressing Industry Requirements</h3>
<ul>
  <li><strong>Reducing Fleet Downtime &amp; Safety Risk (Telemetry):</strong> Traditional car rental systems rely on manual spreadsheets to track oil/service intervals, leading to unexpected breakdowns and lost revenue. DriveSmart Pro automatically compares post-rental odometer increments against <code>service_interval_km</code>, sets <code>needs_maintenance = True</code> to block unsafe bookings, and dispatches instant alerts to Admins via <code>FleetMaintenanceObserver</code>.</li>
  <li><strong>Maximizing Fleet Utilization &amp; Conversion (Smart Recommender &amp; Waitlist):</strong> Customers overwhelmed by static vehicle lists often abandon bookings. Our multi-factor recommender ranks available cars by trip duration eligibility, budget fit, category preference, and sustainability <code>eco_score</code>. If a preferred car is unavailable, one-click waitlist registration retains demand and notifies customers automatically via <code>WaitlistNotificationObserver</code> as soon as the vehicle returns or completes maintenance.</li>
  <li><strong>Revenue Optimization &amp; Customer Retention (Dynamic &amp; Loyalty Pricing):</strong> Using the Strategy pattern, <code>SmartDynamicPricingStrategy</code> applies transparent +15% weekend demand adjustments while rewarding 7+ day bookings (-10%) and repeat customers earning 100+ loyalty points (-5%), driving both higher revenue per peak day and repeat customer loyalty.</li>
</ul>
"""
    return _wrap_html("Design and Architecture - DriveSmart Pro", body)


def build_maintenance_and_support_html() -> str:
    """Construct Task 3 Software Evolution: Maintenance, Versioning, & Backward Compatibility HTML."""
    body = """
<div class="cover">
  <div class="badge">MSE800 PROFESSIONAL SOFTWARE ENGINEERING — TASK 3</div>
  <h1>Software Evolution: Maintenance &amp; Support Plan</h1>
  <p><strong>System:</strong> DriveSmart Pro — Object-Oriented Car Rental System (v1.0.0)</p>
  <p><strong>Programme:</strong> Master of Software Engineering (Level 8) | Yoobee College of Creative Innovation</p>
  <p><strong>Author:</strong> Janvi Ramani | <strong>Learning Outcome:</strong> LO2 (GPO4)</p>
</div>

<h2>1. Software Maintenance Strategy</h2>
<p>
  Long-lived enterprise software spends 60–80% of its lifecycle cost in post-release evolution. To keep
  <strong>DriveSmart Pro</strong> reliable as fleet size, pricing rules, and integrations grow, maintenance
  is governed across all four IEEE 14764 maintenance categories:
</p>

<table>
  <thead>
    <tr><th>Category</th><th>Trigger / Scope</th><th>Operational Process in DriveSmart Pro</th></tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Corrective</strong></td>
      <td>Production defects, UI validation bugs, or edge-case booking conflicts</td>
      <td>Issues are triaged by severity (P1–P4). P1/P2 defects trigger a dedicated <code>hotfix/*</code> branch from the latest release tag, require a failing regression test in <code>tests/</code> before patching, and ship as a <code>PATCH</code> release.</td>
    </tr>
    <tr>
      <td><strong>Adaptive</strong></td>
      <td>OS updates (macOS/Windows), Python 3.15+ upgrades, or external API changes</td>
      <td>Business logic relies strictly on Python Standard Library primitives and repository interfaces, isolating external changes (e.g., migrating SQLite to PostgreSQL or integrating a live OBD-II telematics REST API) to <code>src/repositories/</code> and <code>src/patterns/db_manager.py</code>.</td>
    </tr>
    <tr>
      <td><strong>Perfective</strong></td>
      <td>Performance tuning, dynamic pricing refinements, or UX improvements</td>
      <td>Quarterly performance audits review SQLite <code>EXPLAIN QUERY PLAN</code> outputs on indexed columns (<code>idx_bookings_car_dates</code>) and refine recommender weights or pricing rules via new <code>PricingStrategy</code> implementations.</td>
    </tr>
    <tr>
      <td><strong>Preventive</strong></td>
      <td>Technical debt reduction, static analysis, and dependency hygiene</td>
      <td>Automated CI checks run <code>ruff check</code>, <code>ruff format --check</code>, and <code>pytest --cov=src</code> on every pull request. Code coverage thresholds (&ge;85% on core services) prevent structural decay.</td>
    </tr>
  </tbody>
</table>

<h3>Workflow for Updates, Bug Fixes, and New Feature Additions</h3>
<ol>
  <li><strong>Defect Triage &amp; Bug Fixes:</strong> Log defect with reproduction steps &rarr; assign SLA (P1 Critical: 24h; P2 High: 3 days; P3 Medium: next sprint) &rarr; write failing unit test &rarr; implement minimal fix &rarr; run full <code>pytest</code> &amp; <code>ruff</code> gate &rarr; tag patch release.</li>
  <li><strong>New Feature Additions:</strong> Author lightweight design RFC &rarr; extend domain interfaces/patterns (e.g., add a new <code>PricingStrategy</code> or <code>EventObserver</code> without editing existing services) &rarr; add forward SQLite migration if schema changes &rarr; update <code>README.md</code> and automated tests &rarr; release under a <code>MINOR</code> version bump.</li>
  <li><strong>Security &amp; Dependency Updates:</strong> Audit <code>requirements.txt</code> quarterly, rebuild standalone executables via <code>scripts/build_release.py</code>, and smoke-test the extracted release artifact before distribution.</li>
</ol>

<h2>2. Versioning Strategy</h2>
<p>
  DriveSmart Pro enforces <strong>Semantic Versioning 2.0.0 (<code>MAJOR.MINOR.PATCH</code>)</strong>
  synchronized across <code>pyproject.toml</code>, <code>src/__init__.py</code>, <code>src/config.py</code>,
  Git release tags (<code>v1.0.0</code>), and <code>CHANGELOG.md</code>.
</p>
<table>
  <thead>
    <tr><th>Segment</th><th>When Incremented</th><th>DriveSmart Pro Example</th></tr>
  </thead>
  <tbody>
    <tr><td><strong>MAJOR (X.0.0)</strong></td><td>Incompatible database schema breaks, removed public service signatures, or major platform rewrite</td><td><code>v2.0.0</code>: Migrating local SQLite desktop storage to a multi-branch REST API + PostgreSQL architecture.</td></tr>
    <tr><td><strong>MINOR (1.Y.0)</strong></td><td>Backward-compatible new features, new pricing strategies, or additive database columns/tables</td><td><code>v1.1.0</code>: Adding a seasonal holiday pricing strategy or PDF invoice export for completed bookings.</td></tr>
    <tr><td><strong>PATCH (1.0.Z)</strong></td><td>Backward-compatible bug fixes, security patches, and performance optimizations</td><td><code>v1.0.1</code>: Fixing an edge case in leap-year date validation or optimizing fleet search filtering.</td></tr>
  </tbody>
</table>

<h3>Branching &amp; Release Governance</h3>
<ul>
  <li><strong><code>main</code></strong>: Always deployable; every commit on <code>main</code> corresponds to a tested, tagged release build (<code>vX.Y.Z</code>) packaged with <code>scripts/build_release.py</code>.</li>
  <li><strong><code>develop</code> / Feature Branches (<code>feat/*</code>, <code>fix/*</code>)</strong>: Short-lived branches merged only after passing all unit/integration tests and PEP 8 checks.</li>
  <li><strong><code>hotfix/*</code></strong>: Branched directly from the production tag for urgent corrective patches and merged back into both <code>main</code> and <code>develop</code>.</li>
</ul>

<h2>3. Backward Compatibility Strategy</h2>
<p>
  Upgrading deployed Car Rental installations must never corrupt existing customer accounts, fleet inventory,
  or historical booking records. DriveSmart Pro guarantees backward compatibility across three dimensions:
</p>
<ol>
  <li>
    <strong>Versioned Database Schema Migrations:</strong>
    <code>DatabaseManager</code> already maintains a persistent <code>schema_migrations(version, applied_at, description)</code>
    table (currently at <code>SCHEMA_VERSION = 1</code>). Future releases increment <code>SCHEMA_VERSION</code> and
    execute idempotent, transactional migration steps on startup using an <em>additive-first</em> policy:
    <ul>
      <li>New columns must include safe <code>DEFAULT</code> values (e.g., <code>ALTER TABLE cars ADD COLUMN vin TEXT NOT NULL DEFAULT ''</code>).</li>
      <li>Destructive column drops or renames follow a two-release expand-and-contract cycle with automatic pre-migration backups (<code>car_rental.db.bak</code>).</li>
    </ul>
  </li>
  <li>
    <strong>Service Interface &amp; DTO Compatibility:</strong>
    Service methods accept optional keyword parameters with sensible defaults (e.g., <code>add_ons: list[str] | None = None</code>)
    so existing callers and tests continue functioning without modification. Deprecated methods emit Python
    <code>DeprecationWarning</code> notices for at least one full <code>MINOR</code> release cycle before removal in a <code>MAJOR</code> release.
  </li>
  <li>
    <strong>Serialization &amp; Stored JSON Compatibility:</strong>
    Columns storing structured payloads (<code>add_ons_json</code>, <code>fee_notes_json</code>) use defensive
    <code>json.loads(val or "[]")</code> parsing with fallback defaults so legacy rows deserialize safely under newer application binaries.
  </li>
</ol>

<h2>4. Importance of Software Engineering Principles for Long-Term Success</h2>
<p>
  Applying rigorous software engineering principles from inception directly reduces Total Cost of Ownership (TCO)
  and prevents architectural rot over the system's operational lifespan:
</p>
<ul>
  <li><strong>SOLID Principles &amp; Encapsulation:</strong> Domain validation inside <code>Car</code> and <code>Booking</code> properties prevents invalid state from ever entering persistence. Single Responsibility across <code>AuthService</code>, <code>CarService</code>, and <code>BookingService</code> ensures a change in tax rules never risks breaking authentication.</li>
  <li><strong>Open/Closed &amp; Pattern-Driven Extensibility:</strong> Using <code>PricingStrategy</code> and <code>UserFactory</code> allows new business rules or user roles (e.g., Corporate Fleet Partner) to be added via new classes rather than invasive edits to tested conditional chains.</li>
  <li><strong>Automated Regression Safety Net:</strong> High-coverage <code>pytest</code> suites backed by isolated in-memory SQLite fixtures give engineers confidence to refactor internals, optimize queries, and ship frequent updates without introducing regressions.</li>
  <li><strong>Documentation &amp; Coding Standards:</strong> Consistent PEP 8 formatting (<code>ruff</code>), type annotations, and UML blueprints reduce onboarding time for new developers and ensure auditability throughout the software development lifecycle.</li>
</ul>
"""
    return _wrap_html("Maintenance and Support - DriveSmart Pro", body)


def build_readme_html(readme_md_path: Path) -> str:
    """Convert README.md to clean print-ready HTML via pandoc, wrapped in our styled shell."""
    raw_fragment = subprocess.check_output(
        ["pandoc", str(readme_md_path), "-f", "gfm", "-t", "html"],
        text=True,
    )
    cover = """
<div class="cover">
  <div class="badge">MSE800 PROFESSIONAL SOFTWARE ENGINEERING — USER &amp; PROGRAMMER DOCUMENTATION</div>
  <h1>ReadMe &amp; User Documentation</h1>
  <p><strong>System:</strong> DriveSmart Pro — Object-Oriented Car Rental System (v1.0.0)</p>
  <p><strong>Programme:</strong> Master of Software Engineering (Level 8) | Yoobee College of Creative Innovation</p>
  <p><strong>Developer:</strong> Janvi Ramani | <strong>License:</strong> MIT</p>
</div>
"""
    return _wrap_html("ReadMe - DriveSmart Pro", cover + raw_fragment)


def main() -> None:
    """Generate SVG diagrams, HTML sources, and all 3 Blackboard submission PDFs."""
    root = Path(__file__).resolve().parent.parent
    docs_dir = root / "docs"
    diagrams_dir = docs_dir / "diagrams"
    submission_dir = root / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)

    generate_all_diagrams(diagrams_dir)

    design_html = docs_dir / "Design_and_Architecture.html"
    design_html.write_text(build_design_and_architecture_html(diagrams_dir), encoding="utf-8")
    _render_pdf(design_html, submission_dir / "Design_and_Architecture.pdf")

    maint_html = docs_dir / "Maintenance_and_Support.html"
    maint_html.write_text(build_maintenance_and_support_html(), encoding="utf-8")
    _render_pdf(maint_html, submission_dir / "Maintenance_and_Support.pdf")

    readme_html = docs_dir / "ReadMe.html"
    readme_html.write_text(build_readme_html(root / "README.md"), encoding="utf-8")
    _render_pdf(readme_html, submission_dir / "ReadMe.pdf")

    print("Generated all diagrams and submission PDFs successfully.")


if __name__ == "__main__":
    main()
