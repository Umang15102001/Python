"""Generate clean, vector-sharp UML 2.5 & Architectural SVG diagrams for MSE800."""

from __future__ import annotations

from pathlib import Path


def write_architecture_svg(out_path: Path) -> None:
    """Create High-Level Layered & Pattern-Driven Architectural Diagram."""
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 520" width="960" height="520" font-family="Helvetica, Arial, sans-serif">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#334155"/>
    </marker>
    <marker id="dasharrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#0f766e"/>
    </marker>
  </defs>
  <rect width="960" height="520" fill="#f8fafc" rx="8"/>
  <text x="480" y="30" text-anchor="middle" font-size="17" font-weight="bold" fill="#0f172a">DriveSmart Pro — Layered Object-Oriented &amp; Event-Driven Architecture</text>

  <!-- Presentation Layer -->
  <rect x="30" y="50" width="620" height="90" rx="8" fill="#dbeafe" stroke="#2563eb" stroke-width="1.5"/>
  <text x="45" y="70" font-size="12" font-weight="bold" fill="#1e3a8a">PRESENTATION LAYER (Tkinter GUI — src/ui/)</text>
  <rect x="48" y="82" width="175" height="44" rx="5" fill="#ffffff" stroke="#3b82f6"/>
  <text x="135" y="102" text-anchor="middle" font-size="11" font-weight="bold" fill="#0f172a">AuthView</text>
  <text x="135" y="117" text-anchor="middle" font-size="9.5" fill="#475569">Login &amp; Customer Register</text>
  <rect x="250" y="82" width="185" height="44" rx="5" fill="#ffffff" stroke="#3b82f6"/>
  <text x="342" y="102" text-anchor="middle" font-size="11" font-weight="bold" fill="#0f172a">CustomerDashboardView</text>
  <text x="342" y="117" text-anchor="middle" font-size="9.5" fill="#475569">Browse, Book, Recommender, Alerts</text>
  <rect x="462" y="82" width="172" height="44" rx="5" fill="#ffffff" stroke="#3b82f6"/>
  <text x="548" y="102" text-anchor="middle" font-size="11" font-weight="bold" fill="#0f172a">AdminDashboardView</text>
  <text x="548" y="117" text-anchor="middle" font-size="9.5" fill="#475569">Fleet CRUD, Approvals, Telemetry</text>

  <!-- Service Layer -->
  <rect x="30" y="165" width="620" height="95" rx="8" fill="#e0e7ff" stroke="#4f46e5" stroke-width="1.5"/>
  <text x="45" y="185" font-size="12" font-weight="bold" fill="#312e81">BUSINESS SERVICE LAYER (RBAC &amp; Domain Workflows — src/services/)</text>
  <rect x="45" y="198" width="135" height="48" rx="5" fill="#ffffff" stroke="#6366f1"/>
  <text x="112" y="218" text-anchor="middle" font-size="11" font-weight="bold" fill="#0f172a">AuthService</text>
  <text x="112" y="233" text-anchor="middle" font-size="9" fill="#475569">PBKDF2 Auth &amp; RBAC</text>
  <rect x="195" y="198" width="135" height="48" rx="5" fill="#ffffff" stroke="#6366f1"/>
  <text x="262" y="218" text-anchor="middle" font-size="11" font-weight="bold" fill="#0f172a">CarService</text>
  <text x="262" y="233" text-anchor="middle" font-size="9" fill="#475569">Fleet CRUD &amp; Search</text>
  <rect x="345" y="198" width="140" height="48" rx="5" fill="#ffffff" stroke="#6366f1"/>
  <text x="415" y="218" text-anchor="middle" font-size="11" font-weight="bold" fill="#0f172a">BookingService</text>
  <text x="415" y="233" text-anchor="middle" font-size="9" fill="#475569">Quotes, Overlap, Decisions</text>
  <rect x="500" y="198" width="135" height="48" rx="5" fill="#ffffff" stroke="#6366f1"/>
  <text x="567" y="218" text-anchor="middle" font-size="11" font-weight="bold" fill="#0f172a">InnovationService</text>
  <text x="567" y="233" text-anchor="middle" font-size="9" fill="#475569">Recommender &amp; Telemetry</text>

  <!-- Repository Layer -->
  <rect x="30" y="285" width="620" height="90" rx="8" fill="#dcfce7" stroke="#16a34a" stroke-width="1.5"/>
  <text x="45" y="305" font-size="12" font-weight="bold" fill="#14532d">DATA ACCESS / REPOSITORY LAYER (Parameterized SQL — src/repositories/)</text>
  <rect x="45" y="317" width="135" height="44" rx="5" fill="#ffffff" stroke="#22c55e"/>
  <text x="112" y="343" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#0f172a">UserRepository</text>
  <rect x="195" y="317" width="135" height="44" rx="5" fill="#ffffff" stroke="#22c55e"/>
  <text x="262" y="343" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#0f172a">CarRepository</text>
  <rect x="345" y="317" width="140" height="44" rx="5" fill="#ffffff" stroke="#22c55e"/>
  <text x="415" y="343" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#0f172a">BookingRepository</text>
  <rect x="500" y="317" width="135" height="44" rx="5" fill="#ffffff" stroke="#22c55e"/>
  <text x="567" y="343" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#0f172a">NotificationRepo</text>

  <!-- Persistence Layer -->
  <rect x="30" y="400" width="620" height="90" rx="8" fill="#fef3c7" stroke="#d97706" stroke-width="1.5"/>
  <text x="45" y="420" font-size="12" font-weight="bold" fill="#78350f">PERSISTENCE LAYER (Singleton Pattern — src/patterns/db_manager.py)</text>
  <rect x="65" y="432" width="250" height="44" rx="5" fill="#ffffff" stroke="#f59e0b"/>
  <text x="190" y="451" text-anchor="middle" font-size="11" font-weight="bold" fill="#0f172a">DatabaseManager &lt;&lt;Singleton&gt;&gt;</text>
  <text x="190" y="466" text-anchor="middle" font-size="9.5" fill="#475569">Thread-safe Connection, WAL, Schema Migrations</text>
  <rect x="360" y="432" width="255" height="44" rx="5" fill="#ffffff" stroke="#f59e0b"/>
  <text x="487" y="451" text-anchor="middle" font-size="11" font-weight="bold" fill="#0f172a">SQLite 3 Database (car_rental.db)</text>
  <text x="487" y="466" text-anchor="middle" font-size="9.5" fill="#475569">users | cars | bookings | notifications | waitlist</text>

  <!-- Design Patterns Cross-Cutting Sidebar -->
  <rect x="675" y="50" width="255" height="440" rx="8" fill="#f1f5f9" stroke="#475569" stroke-width="1.5"/>
  <text x="802" y="75" text-anchor="middle" font-size="12" font-weight="bold" fill="#0f172a">DESIGN PATTERNS &amp; DOMAIN</text>

  <rect x="692" y="92" width="220" height="75" rx="6" fill="#ffffff" stroke="#0f766e" stroke-width="1.5"/>
  <text x="802" y="112" text-anchor="middle" font-size="11" font-weight="bold" fill="#0f766e">&lt;&lt;Factory Method&gt;&gt; UserFactory</text>
  <text x="802" y="130" text-anchor="middle" font-size="9.5" fill="#334155">CustomerCreator / AdminCreator</text>
  <text x="802" y="146" text-anchor="middle" font-size="9.5" fill="#475569">Instantiates role subclasses</text>

  <rect x="692" y="182" width="220" height="82" rx="6" fill="#ffffff" stroke="#0f766e" stroke-width="1.5"/>
  <text x="802" y="202" text-anchor="middle" font-size="11" font-weight="bold" fill="#0f766e">&lt;&lt;Strategy&gt;&gt; PricingStrategy</text>
  <text x="802" y="220" text-anchor="middle" font-size="9.5" fill="#334155">StandardPricingStrategy</text>
  <text x="802" y="236" text-anchor="middle" font-size="9.5" fill="#334155">SmartDynamicPricingStrategy</text>
  <text x="802" y="252" text-anchor="middle" font-size="9" fill="#475569">Surge, Add-ons, Multi-day, Loyalty</text>

  <rect x="692" y="280" width="220" height="98" rx="6" fill="#ffffff" stroke="#0f766e" stroke-width="1.5"/>
  <text x="802" y="300" text-anchor="middle" font-size="11" font-weight="bold" fill="#0f766e">&lt;&lt;Observer&gt;&gt; RentalEventBus</text>
  <text x="802" y="318" text-anchor="middle" font-size="9.5" fill="#334155">CustomerNotificationObserver</text>
  <text x="802" y="334" text-anchor="middle" font-size="9.5" fill="#334155">WaitlistNotificationObserver</text>
  <text x="802" y="350" text-anchor="middle" font-size="9.5" fill="#334155">FleetMaintenanceObserver</text>
  <text x="802" y="366" text-anchor="middle" font-size="9" fill="#475569">Decouples events from side effects</text>

  <rect x="692" y="394" width="220" height="78" rx="6" fill="#ffffff" stroke="#64748b"/>
  <text x="802" y="414" text-anchor="middle" font-size="11" font-weight="bold" fill="#0f172a">Domain Entities (src/models/)</text>
  <text x="802" y="432" text-anchor="middle" font-size="9.5" fill="#334155">User (ABC) -&gt; Customer | Admin</text>
  <text x="802" y="448" text-anchor="middle" font-size="9.5" fill="#334155">Car | Booking | FeeBreakdown</text>
  <text x="802" y="463" text-anchor="middle" font-size="9" fill="#475569">Encapsulation &amp; property guards</text>

  <!-- Vertical Arrows -->
  <line x1="340" y1="140" x2="340" y2="165" stroke="#334155" stroke-width="1.8" marker-end="url(#arrow)"/>
  <line x1="340" y1="260" x2="340" y2="285" stroke="#334155" stroke-width="1.8" marker-end="url(#arrow)"/>
  <line x1="340" y1="375" x2="340" y2="400" stroke="#334155" stroke-width="1.8" marker-end="url(#arrow)"/>
  <line x1="315" y1="454" x2="360" y2="454" stroke="#334155" stroke-width="1.5" marker-end="url(#arrow)"/>

  <!-- Cross-cutting dashed arrows -->
  <line x1="650" y1="220" x2="692" y2="130" stroke="#0f766e" stroke-width="1.4" stroke-dasharray="5,3" marker-end="url(#dasharrow)"/>
  <line x1="650" y1="225" x2="692" y2="225" stroke="#0f766e" stroke-width="1.4" stroke-dasharray="5,3" marker-end="url(#dasharrow)"/>
  <line x1="650" y1="232" x2="692" y2="328" stroke="#0f766e" stroke-width="1.4" stroke-dasharray="5,3" marker-end="url(#dasharrow)"/>
</svg>
"""
    out_path.write_text(svg, encoding="utf-8")


def write_use_case_svg(out_path: Path) -> None:
    """Create UML 2.5 Use Case Diagram covering Customer, Admin, and Telemetry interactions."""
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 590" width="960" height="590" font-family="Helvetica, Arial, sans-serif">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#475569"/>
    </marker>
  </defs>
  <rect width="960" height="590" fill="#f8fafc" rx="8"/>
  <text x="480" y="28" text-anchor="middle" font-size="17" font-weight="bold" fill="#0f172a">UML Use Case Diagram — DriveSmart Pro Car Rental System</text>

  <!-- System Boundary -->
  <rect x="195" y="45" width="570" height="525" rx="10" fill="#ffffff" stroke="#1e293b" stroke-width="2"/>
  <text x="480" y="68" text-anchor="middle" font-size="13" font-weight="bold" fill="#1e293b">DriveSmart Pro Car Rental System</text>

  <!-- Customer Actor (Left) -->
  <circle cx="85" cy="190" r="18" fill="#dbeafe" stroke="#1d4ed8" stroke-width="2"/>
  <line x1="85" y1="208" x2="85" y2="262" stroke="#1d4ed8" stroke-width="2"/>
  <line x1="55" y1="228" x2="115" y2="228" stroke="#1d4ed8" stroke-width="2"/>
  <line x1="85" y1="262" x2="62" y2="300" stroke="#1d4ed8" stroke-width="2"/>
  <line x1="85" y1="262" x2="108" y2="300" stroke="#1d4ed8" stroke-width="2"/>
  <text x="85" y="322" text-anchor="middle" font-size="13" font-weight="bold" fill="#1e3a8a">Customer</text>

  <!-- Admin Actor (Right) -->
  <circle cx="875" cy="240" r="18" fill="#fee2e2" stroke="#b91c1c" stroke-width="2"/>
  <line x1="875" y1="258" x2="875" y2="312" stroke="#b91c1c" stroke-width="2"/>
  <line x1="845" y1="278" x2="905" y2="278" stroke="#b91c1c" stroke-width="2"/>
  <line x1="875" y1="312" x2="852" y2="350" stroke="#b91c1c" stroke-width="2"/>
  <line x1="875" y1="312" x2="898" y2="350" stroke="#b91c1c" stroke-width="2"/>
  <text x="875" y="372" text-anchor="middle" font-size="13" font-weight="bold" fill="#7f1d1d">Administrator</text>

  <!-- IoT Telemetry / Observer System Actor (Right Bottom) -->
  <rect x="815" y="455" width="120" height="52" rx="6" fill="#ecfdf5" stroke="#047857" stroke-width="1.8"/>
  <text x="875" y="477" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#065f46">&lt;&lt;system&gt;&gt;</text>
  <text x="875" y="494" text-anchor="middle" font-size="11" font-weight="bold" fill="#065f46">EventBus / Telemetry</text>

  <!-- Shared / Auth Use Cases -->
  <ellipse cx="480" cy="105" rx="125" ry="22" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
  <text x="480" y="109" text-anchor="middle" font-size="11" font-weight="bold" fill="#1e293b">UC-01: Register &amp; Login</text>

  <!-- Customer Use Cases -->
  <ellipse cx="345" cy="168" rx="125" ry="22" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
  <text x="345" y="172" text-anchor="middle" font-size="11" fill="#1e293b">UC-02: View &amp; Filter Available Cars</text>

  <ellipse cx="345" cy="230" rx="125" ry="22" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
  <text x="345" y="234" text-anchor="middle" font-size="11" fill="#1e293b">UC-03: Book Car &amp; Specify Dates</text>

  <ellipse cx="620" cy="230" rx="125" ry="22" fill="#f0fdfa" stroke="#0d9488" stroke-width="1.5"/>
  <text x="620" y="234" text-anchor="middle" font-size="11" fill="#0f766e">UC-04: Calculate Dynamic Fees</text>

  <ellipse cx="345" cy="292" rx="125" ry="22" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
  <text x="345" y="296" text-anchor="middle" font-size="11" fill="#1e293b">UC-05: Cancel Pending Booking</text>

  <ellipse cx="345" cy="354" rx="125" ry="22" fill="#f0fdfa" stroke="#0d9488" stroke-width="1.5"/>
  <text x="345" y="358" text-anchor="middle" font-size="11" fill="#0f766e">UC-06: Smart Vehicle Recommender</text>

  <ellipse cx="345" cy="416" rx="125" ry="22" fill="#f0fdfa" stroke="#0d9488" stroke-width="1.5"/>
  <text x="345" y="420" text-anchor="middle" font-size="11" fill="#0f766e">UC-07: Join Waitlist &amp; View Alerts</text>

  <!-- Admin Use Cases -->
  <ellipse cx="615" cy="168" rx="125" ry="22" fill="#fef2f2" stroke="#dc2626" stroke-width="1.5"/>
  <text x="615" y="172" text-anchor="middle" font-size="11" fill="#1e293b">UC-08: Add / Update / Delete Cars</text>

  <ellipse cx="615" cy="322" rx="125" ry="22" fill="#fef2f2" stroke="#dc2626" stroke-width="1.5"/>
  <text x="615" y="326" text-anchor="middle" font-size="11" fill="#1e293b">UC-09: Approve / Reject Bookings</text>

  <ellipse cx="615" cy="386" rx="125" ry="22" fill="#fef2f2" stroke="#dc2626" stroke-width="1.5"/>
  <text x="615" y="390" text-anchor="middle" font-size="11" fill="#1e293b">UC-10: Complete Return (+Mileage)</text>

  <ellipse cx="615" cy="468" rx="125" ry="22" fill="#ecfdf5" stroke="#059669" stroke-width="1.5"/>
  <text x="615" y="472" text-anchor="middle" font-size="11" fill="#065f46">UC-11: Manage Telemetry &amp; Service</text>

  <ellipse cx="475" cy="528" rx="150" ry="22" fill="#ecfdf5" stroke="#059669" stroke-width="1.5"/>
  <text x="475" y="532" text-anchor="middle" font-size="11" fill="#065f46">UC-12: Dispatch Observer Notifications</text>

  <!-- Associations Customer -->
  <line x1="115" y1="210" x2="355" y2="108" stroke="#334155" stroke-width="1.3"/>
  <line x1="115" y1="220" x2="220" y2="168" stroke="#334155" stroke-width="1.3"/>
  <line x1="115" y1="230" x2="220" y2="230" stroke="#334155" stroke-width="1.3"/>
  <line x1="115" y1="242" x2="220" y2="292" stroke="#334155" stroke-width="1.3"/>
  <line x1="115" y1="252" x2="220" y2="354" stroke="#334155" stroke-width="1.3"/>
  <line x1="115" y1="262" x2="220" y2="416" stroke="#334155" stroke-width="1.3"/>

  <!-- Associations Admin -->
  <line x1="845" y1="250" x2="605" y2="108" stroke="#334155" stroke-width="1.3"/>
  <line x1="845" y1="258" x2="740" y2="168" stroke="#334155" stroke-width="1.3"/>
  <line x1="845" y1="278" x2="740" y2="322" stroke="#334155" stroke-width="1.3"/>
  <line x1="845" y1="292" x2="740" y2="386" stroke="#334155" stroke-width="1.3"/>
  <line x1="845" y1="305" x2="740" y2="468" stroke="#334155" stroke-width="1.3"/>

  <!-- Telemetry System associations -->
  <line x1="815" y1="478" x2="740" y2="468" stroke="#047857" stroke-width="1.3"/>
  <line x1="815" y1="490" x2="625" y2="528" stroke="#047857" stroke-width="1.3"/>

  <!-- Include / Extend dashed lines -->
  <line x1="470" y1="230" x2="495" y2="230" stroke="#475569" stroke-width="1.3" stroke-dasharray="4,3" marker-end="url(#arrow)"/>
  <text x="482" y="220" text-anchor="middle" font-size="9" font-style="italic" fill="#475569">&lt;&lt;include&gt;&gt;</text>

  <line x1="615" y1="408" x2="615" y2="446" stroke="#475569" stroke-width="1.3" stroke-dasharray="4,3" marker-end="url(#arrow)"/>
  <text x="652" y="430" text-anchor="middle" font-size="9" font-style="italic" fill="#475569">&lt;&lt;extend&gt;&gt;</text>
</svg>
"""
    out_path.write_text(svg, encoding="utf-8")


def write_class_svg(out_path: Path) -> None:
    """Create UML 2.5 Class Diagram depicting inheritance, associations, and patterns."""
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 660" width="1000" height="660" font-family="Helvetica, Arial, sans-serif">
  <defs>
    <marker id="inherit" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="10" markerHeight="10" orient="auto">
      <path d="M 1 1 L 11 6 L 1 11 z" fill="#ffffff" stroke="#1e293b" stroke-width="1.5"/>
    </marker>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#334155"/>
    </marker>
  </defs>
  <rect width="1000" height="660" fill="#f8fafc" rx="8"/>
  <text x="500" y="28" text-anchor="middle" font-size="17" font-weight="bold" fill="#0f172a">UML Class Diagram — Domain Models &amp; Design Patterns</text>

  <!-- Abstract User -->
  <rect x="30" y="50" width="230" height="125" fill="#ffffff" stroke="#1e293b" stroke-width="1.5"/>
  <rect x="30" y="50" width="230" height="34" fill="#dbeafe" stroke="#1e293b"/>
  <text x="145" y="64" text-anchor="middle" font-size="9.5" fill="#1e3a8a">&lt;&lt;abstract&gt;&gt;</text>
  <text x="145" y="79" text-anchor="middle" font-size="12" font-weight="bold" font-style="italic" fill="#0f172a">User</text>
  <line x1="30" y1="126" x2="260" y2="126" stroke="#cbd5e1"/>
  <text x="38" y="99" font-size="9.5" fill="#334155"># _user_id: int | None</text>
  <text x="38" y="112" font-size="9.5" fill="#334155"># _username, _email, _role</text>
  <text x="38" y="123" font-size="9.5" fill="#334155"># _password_hash, _salt</text>
  <text x="38" y="142" font-size="9.5" font-style="italic" fill="#0f172a">+ get_permissions()* : tuple[str]</text>
  <text x="38" y="156" font-size="9.5" fill="#0f172a">+ has_permission(perm) : bool</text>

  <!-- Customer -->
  <rect x="20" y="215" width="125" height="105" fill="#ffffff" stroke="#1e293b" stroke-width="1.5"/>
  <rect x="20" y="215" width="125" height="24" fill="#eff6ff" stroke="#1e293b"/>
  <text x="82" y="231" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#0f172a">Customer</text>
  <text x="26" y="254" font-size="9" fill="#334155">- _driver_license</text>
  <text x="26" y="267" font-size="9" fill="#334155">- _phone</text>
  <text x="26" y="280" font-size="9" fill="#334155">- _loyalty_points: int</text>
  <line x1="20" y1="288" x2="145" y2="288" stroke="#cbd5e1"/>
  <text x="26" y="303" font-size="9" fill="#0f172a">+ get_permissions()</text>

  <!-- Admin -->
  <rect x="160" y="215" width="125" height="105" fill="#ffffff" stroke="#1e293b" stroke-width="1.5"/>
  <rect x="160" y="215" width="125" height="24" fill="#fef2f2" stroke="#1e293b"/>
  <text x="222" y="231" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#0f172a">Admin</text>
  <text x="166" y="254" font-size="9" fill="#334155">- _staff_id: str</text>
  <text x="166" y="267" font-size="9" fill="#334155">- _department: str</text>
  <line x1="160" y1="288" x2="285" y2="288" stroke="#cbd5e1"/>
  <text x="166" y="303" font-size="9" fill="#0f172a">+ get_permissions()</text>

  <!-- Inheritance lines User -->
  <line x1="82" y1="215" x2="120" y2="175" stroke="#1e293b" stroke-width="1.4" marker-end="url(#inherit)"/>
  <line x1="222" y1="215" x2="175" y2="175" stroke="#1e293b" stroke-width="1.4" marker-end="url(#inherit)"/>

  <!-- UserFactory -->
  <rect x="310" y="55" width="210" height="90" fill="#ffffff" stroke="#0f766e" stroke-width="1.5"/>
  <rect x="310" y="55" width="210" height="32" fill="#ccfbf1" stroke="#0f766e"/>
  <text x="415" y="68" text-anchor="middle" font-size="9.5" fill="#0f766e">&lt;&lt;Factory Method&gt;&gt;</text>
  <text x="415" y="82" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#0f172a">UserFactory / UserCreator</text>
  <text x="318" y="106" font-size="9.5" fill="#334155">- _creators: dict[UserRole, Creator]</text>
  <line x1="310" y1="115" x2="520" y2="115" stroke="#cbd5e1"/>
  <text x="318" y="132" font-size="9.5" fill="#0f172a">+ create_user(role, data) : User</text>
  <line x1="310" y1="100" x2="260" y2="100" stroke="#0f766e" stroke-width="1.3" stroke-dasharray="4,3" marker-end="url(#arrow)"/>

  <!-- Booking -->
  <rect x="315" y="190" width="225" height="165" fill="#ffffff" stroke="#1e293b" stroke-width="1.5"/>
  <rect x="315" y="190" width="225" height="26" fill="#e0e7ff" stroke="#1e293b"/>
  <text x="427" y="207" text-anchor="middle" font-size="12" font-weight="bold" fill="#0f172a">Booking</text>
  <text x="323" y="232" font-size="9.5" fill="#334155">- _booking_id, _customer_id, _car_id</text>
  <text x="323" y="246" font-size="9.5" fill="#334155">- _start_date, _end_date: date</text>
  <text x="323" y="260" font-size="9.5" fill="#334155">- _driver_license_snapshot: str</text>
  <text x="323" y="274" font-size="9.5" fill="#334155">- _add_ons: list[str]</text>
  <text x="323" y="288" font-size="9.5" fill="#334155">- _fee_breakdown: FeeBreakdown</text>
  <text x="323" y="302" font-size="9.5" fill="#334155">- _status: BookingStatus</text>
  <line x1="315" y1="312" x2="540" y2="312" stroke="#cbd5e1"/>
  <text x="323" y="328" font-size="9.5" fill="#0f172a">+ duration_days() : int</text>
  <text x="323" y="343" font-size="9.5" fill="#0f172a">+ total_fee() : float</text>

  <!-- Customer 1..* Booking -->
  <line x1="145" y1="268" x2="315" y2="268" stroke="#334155" stroke-width="1.4" marker-end="url(#arrow)"/>
  <text x="155" y="262" font-size="9.5" font-weight="bold" fill="#334155">1</text>
  <text x="292" y="262" font-size="9.5" font-weight="bold" fill="#334155">0..*</text>

  <!-- Car -->
  <rect x="600" y="55" width="235" height="205" fill="#ffffff" stroke="#1e293b" stroke-width="1.5"/>
  <rect x="600" y="55" width="235" height="26" fill="#fef3c7" stroke="#1e293b"/>
  <text x="717" y="72" text-anchor="middle" font-size="12" font-weight="bold" fill="#0f172a">Car</text>
  <text x="608" y="96" font-size="9.5" fill="#334155">- _car_id, _make, _model, _year</text>
  <text x="608" y="110" font-size="9.5" fill="#334155">- _mileage: int, _available_now: bool</text>
  <text x="608" y="124" font-size="9.5" fill="#334155">- _min_rent_period, _max_rent_period</text>
  <text x="608" y="138" font-size="9.5" fill="#334155">- _daily_rate: float, _category</text>
  <text x="608" y="152" font-size="9.5" fill="#334155">- _eco_score: int, _fuel_type: str</text>
  <text x="608" y="166" font-size="9.5" fill="#334155">- _last_service_mileage, _needs_maint</text>
  <line x1="600" y1="176" x2="835" y2="176" stroke="#cbd5e1"/>
  <text x="608" y="193" font-size="9.5" fill="#0f172a">+ is_duration_valid(days) : bool</text>
  <text x="608" y="208" font-size="9.5" fill="#0f172a">+ is_service_due() : bool</text>
  <text x="608" y="223" font-size="9.5" fill="#0f172a">+ is_bookable() : bool</text>
  <text x="608" y="238" font-size="9.5" fill="#0f172a">+ set_rent_period_bounds(min, max)</text>

  <!-- Booking *..1 Car -->
  <line x1="540" y1="225" x2="600" y2="165" stroke="#334155" stroke-width="1.4" marker-end="url(#arrow)"/>
  <text x="546" y="238" font-size="9.5" font-weight="bold" fill="#334155">0..*</text>
  <text x="580" y="160" font-size="9.5" font-weight="bold" fill="#334155">1</text>

  <!-- PricingStrategy -->
  <rect x="600" y="295" width="370" height="125" fill="#ffffff" stroke="#0f766e" stroke-width="1.5"/>
  <rect x="600" y="295" width="370" height="32" fill="#ccfbf1" stroke="#0f766e"/>
  <text x="785" y="308" text-anchor="middle" font-size="9.5" fill="#0f766e">&lt;&lt;Strategy Interface&gt;&gt;</text>
  <text x="785" y="322" text-anchor="middle" font-size="11.5" font-weight="bold" font-style="italic" fill="#0f172a">PricingStrategy</text>
  <text x="608" y="346" font-size="9.5" fill="#0f172a">+ calculate_fee(car, start, end, add_ons, pts)* : FeeBreakdown</text>
  <line x1="600" y1="356" x2="970" y2="356" stroke="#cbd5e1"/>
  <text x="608" y="375" font-size="9.5" font-weight="bold" fill="#334155">Implementations:</text>
  <text x="608" y="391" font-size="9.5" fill="#334155">• StandardPricingStrategy (flat daily rate + add-ons + GST)</text>
  <text x="608" y="406" font-size="9.5" fill="#334155">• SmartDynamicPricingStrategy (weekend surge + 7d &amp; loyalty discounts)</text>

  <line x1="540" y1="325" x2="600" y2="325" stroke="#0f766e" stroke-width="1.3" stroke-dasharray="4,3" marker-end="url(#arrow)"/>

  <!-- DatabaseManager Singleton -->
  <rect x="20" y="435" width="275" height="140" fill="#ffffff" stroke="#b45309" stroke-width="1.5"/>
  <rect x="20" y="435" width="275" height="32" fill="#fef3c7" stroke="#b45309"/>
  <text x="157" y="448" text-anchor="middle" font-size="9.5" fill="#92400e">&lt;&lt;Singleton&gt;&gt;</text>
  <text x="157" y="462" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#0f172a">DatabaseManager</text>
  <text x="28" y="485" font-size="9.5" fill="#334155">- _instance: DatabaseManager | None</text>
  <text x="28" y="499" font-size="9.5" fill="#334155">- _lock: threading.Lock</text>
  <text x="28" y="513" font-size="9.5" fill="#334155">- _conn: sqlite3.Connection</text>
  <line x1="20" y1="522" x2="295" y2="522" stroke="#cbd5e1"/>
  <text x="28" y="538" font-size="9.5" fill="#0f172a">+ get_instance(db_path) : DatabaseManager</text>
  <text x="28" y="553" font-size="9.5" fill="#0f172a">+ get_connection() : Connection</text>
  <text x="28" y="568" font-size="9.5" fill="#0f172a">+ initialize_schema() : void</text>

  <!-- Repositories & Services box -->
  <rect x="325" y="435" width="275" height="140" fill="#ffffff" stroke="#4f46e5" stroke-width="1.5"/>
  <rect x="325" y="435" width="275" height="32" fill="#e0e7ff" stroke="#4f46e5"/>
  <text x="462" y="448" text-anchor="middle" font-size="9.5" fill="#312e81">&lt;&lt;Service &amp; Repository Facade&gt;&gt;</text>
  <text x="462" y="462" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#0f172a">AppContext &amp; Services</text>
  <text x="333" y="487" font-size="9.5" fill="#334155">• AuthService -&gt; UserRepository</text>
  <text x="333" y="503" font-size="9.5" fill="#334155">• CarService -&gt; CarRepository</text>
  <text x="333" y="519" font-size="9.5" fill="#334155">• BookingService -&gt; BookingRepository</text>
  <text x="333" y="535" font-size="9.5" fill="#334155">• InnovationService -&gt; NotificationRepo</text>
  <text x="333" y="556" font-size="9" fill="#475569">Injected with Singleton DB &amp; EventBus</text>

  <line x1="325" y1="505" x2="295" y2="505" stroke="#334155" stroke-width="1.4" marker-end="url(#arrow)"/>

  <!-- Observer Pattern -->
  <rect x="625" y="445" width="345" height="150" fill="#ffffff" stroke="#0f766e" stroke-width="1.5"/>
  <rect x="625" y="445" width="345" height="32" fill="#ccfbf1" stroke="#0f766e"/>
  <text x="797" y="458" text-anchor="middle" font-size="9.5" fill="#0f766e">&lt;&lt;Observer Pattern&gt;&gt;</text>
  <text x="797" y="472" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#0f172a">RentalEventBus &amp; EventObservers</text>
  <text x="633" y="495" font-size="9.5" fill="#334155">- _subscribers: dict[EventType, list[EventObserver]]</text>
  <text x="633" y="511" font-size="9.5" fill="#0f172a">+ subscribe(event_type, observer)</text>
  <text x="633" y="526" font-size="9.5" fill="#0f172a">+ publish(event_type, payload)</text>
  <line x1="625" y1="536" x2="970" y2="536" stroke="#cbd5e1"/>
  <text x="633" y="553" font-size="9.5" fill="#334155">• CustomerNotificationObserver (Booking updates)</text>
  <text x="633" y="569" font-size="9.5" fill="#334155">• WaitlistNotificationObserver (Car available alerts)</text>
  <text x="633" y="585" font-size="9.5" fill="#334155">• FleetMaintenanceObserver (Admin telemetry alerts)</text>

  <line x1="600" y1="505" x2="625" y2="505" stroke="#0f766e" stroke-width="1.4" marker-end="url(#arrow)"/>
</svg>
"""
    out_path.write_text(svg, encoding="utf-8")


def write_sequence_svg(out_path: Path) -> None:
    """Create UML 2.5 Sequence Diagram for Booking, Pricing, Admin Approval & Return Telemetry."""
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 620" width="980" height="620" font-family="Helvetica, Arial, sans-serif">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1e293b"/>
    </marker>
    <marker id="ret" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#0f766e"/>
    </marker>
  </defs>
  <rect width="980" height="620" fill="#f8fafc" rx="8"/>
  <text x="490" y="26" text-anchor="middle" font-size="16" font-weight="bold" fill="#0f172a">UML Sequence Diagram — Rental Booking, Fee Calculation, Approval &amp; Telemetry Return</text>

  <!-- Participants -->
  <g font-size="11" font-weight="bold" text-anchor="middle">
    <rect x="20" y="45" width="95" height="34" rx="4" fill="#dbeafe" stroke="#2563eb"/>
    <text x="67" y="66" fill="#1e3a8a">Customer</text>

    <rect x="155" y="45" width="110" height="34" rx="4" fill="#e0e7ff" stroke="#4f46e5"/>
    <text x="210" y="66" fill="#312e81">UI Dashboard</text>

    <rect x="305" y="45" width="120" height="34" rx="4" fill="#e0e7ff" stroke="#4f46e5"/>
    <text x="365" y="66" fill="#312e81">BookingService</text>

    <rect x="465" y="45" width="125" height="34" rx="4" fill="#ccfbf1" stroke="#0f766e"/>
    <text x="527" y="66" fill="#0f766e">PricingStrategy</text>

    <rect x="630" y="45" width="120" height="34" rx="4" fill="#dcfce7" stroke="#16a34a"/>
    <text x="690" y="66" fill="#14532d">Booking/CarRepo</text>

    <rect x="785" y="45" width="95" height="34" rx="4" fill="#ccfbf1" stroke="#0f766e"/>
    <text x="832" y="66" fill="#0f766e">EventBus</text>

    <rect x="900" y="45" width="65" height="34" rx="4" fill="#fee2e2" stroke="#b91c1c"/>
    <text x="932" y="66" fill="#7f1d1d">Admin</text>
  </g>

  <!-- Lifelines -->
  <g stroke="#94a3b8" stroke-width="1.2" stroke-dasharray="5,4">
    <line x1="67" y1="79" x2="67" y2="590"/>
    <line x1="210" y1="79" x2="210" y2="590"/>
    <line x1="365" y1="79" x2="365" y2="590"/>
    <line x1="527" y1="79" x2="527" y2="590"/>
    <line x1="690" y1="79" x2="690" y2="590"/>
    <line x1="832" y1="79" x2="832" y2="590"/>
    <line x1="932" y1="79" x2="932" y2="590"/>
  </g>

  <!-- Phase 1 Box: Quote & Booking -->
  <rect x="15" y="92" width="870" height="215" fill="none" stroke="#cbd5e1" stroke-dasharray="4,2"/>
  <text x="24" y="106" font-size="10" font-weight="bold" fill="#475569">Phase 1: Customer Quote &amp; Booking Request</text>

  <line x1="67" y1="125" x2="210" y2="125" stroke="#1e293b" stroke-width="1.4" marker-end="url(#arrow)"/>
  <text x="138" y="120" text-anchor="middle" font-size="9.5">1. Select car, dates, add-ons</text>

  <line x1="210" y1="150" x2="365" y2="150" stroke="#1e293b" stroke-width="1.4" marker-end="url(#arrow)"/>
  <text x="287" y="145" text-anchor="middle" font-size="9.5">2. calculate_quote()</text>

  <line x1="365" y1="175" x2="527" y2="175" stroke="#1e293b" stroke-width="1.4" marker-end="url(#arrow)"/>
  <text x="446" y="170" text-anchor="middle" font-size="9.5">3. calculate_fee(car, dates)</text>

  <line x1="527" y1="198" x2="365" y2="198" stroke="#0f766e" stroke-width="1.3" stroke-dasharray="4,3" marker-end="url(#ret)"/>
  <text x="446" y="193" text-anchor="middle" font-size="9.5" fill="#0f766e">4. FeeBreakdown</text>

  <line x1="365" y1="218" x2="67" y2="218" stroke="#0f766e" stroke-width="1.3" stroke-dasharray="4,3" marker-end="url(#ret)"/>
  <text x="216" y="213" text-anchor="middle" font-size="9.5" fill="#0f766e">5. Show itemized quote</text>

  <line x1="67" y1="244" x2="365" y2="244" stroke="#1e293b" stroke-width="1.4" marker-end="url(#arrow)"/>
  <text x="216" y="239" text-anchor="middle" font-size="9.5">6. create_booking(customer, car_id, dates)</text>

  <line x1="365" y1="268" x2="690" y2="268" stroke="#1e293b" stroke-width="1.4" marker-end="url(#arrow)"/>
  <text x="527" y="263" text-anchor="middle" font-size="9.5">7. check_overlap() &amp; save(PENDING)</text>

  <line x1="365" y1="292" x2="832" y2="292" stroke="#1e293b" stroke-width="1.4" marker-end="url(#arrow)"/>
  <text x="598" y="287" text-anchor="middle" font-size="9.5">8. publish(BOOKING_CREATED)</text>

  <!-- Phase 2 Box: Admin Approval -->
  <rect x="15" y="320" width="945" height="125" fill="none" stroke="#cbd5e1" stroke-dasharray="4,2"/>
  <text x="24" y="334" font-size="10" font-weight="bold" fill="#475569">Phase 2: Administrator Approval / Rejection</text>

  <line x1="932" y1="358" x2="365" y2="358" stroke="#1e293b" stroke-width="1.4" marker-end="url(#arrow)"/>
  <text x="648" y="352" text-anchor="middle" font-size="9.5">9. approve_booking(admin, booking_id)  [or reject_booking()]</text>

  <line x1="365" y1="384" x2="690" y2="384" stroke="#1e293b" stroke-width="1.4" marker-end="url(#arrow)"/>
  <text x="527" y="378" text-anchor="middle" font-size="9.5">10. update_status(APPROVED) &amp; set available_now=False</text>

  <line x1="365" y1="410" x2="832" y2="410" stroke="#1e293b" stroke-width="1.4" marker-end="url(#arrow)"/>
  <text x="598" y="404" text-anchor="middle" font-size="9.5">11. publish(BOOKING_APPROVED)</text>

  <line x1="832" y1="432" x2="67" y2="432" stroke="#0f766e" stroke-width="1.3" stroke-dasharray="4,3" marker-end="url(#ret)"/>
  <text x="448" y="427" text-anchor="middle" font-size="9.5" fill="#0f766e">12. Persist Notification to Customer Inbox</text>

  <!-- Phase 3 Box: Return & Telemetry -->
  <rect x="15" y="460" width="945" height="120" fill="none" stroke="#cbd5e1" stroke-dasharray="4,2"/>
  <text x="24" y="474" font-size="10" font-weight="bold" fill="#475569">Phase 3: Rental Return, IoT Telemetry Check &amp; Waitlist Notification</text>

  <line x1="932" y1="498" x2="365" y2="498" stroke="#1e293b" stroke-width="1.4" marker-end="url(#arrow)"/>
  <text x="648" y="492" text-anchor="middle" font-size="9.5">13. complete_booking(admin, booking_id, trip_mileage_added)</text>

  <line x1="365" y1="524" x2="690" y2="524" stroke="#1e293b" stroke-width="1.4" marker-end="url(#arrow)"/>
  <text x="527" y="518" text-anchor="middle" font-size="9.5">14. Increment mileage, check is_service_due(), award loyalty points</text>

  <line x1="365" y1="550" x2="832" y2="550" stroke="#1e293b" stroke-width="1.4" marker-end="url(#arrow)"/>
  <text x="598" y="544" text-anchor="middle" font-size="9.5">15. publish(MAINTENANCE_ALERT or CAR_AVAILABLE)</text>

  <line x1="832" y1="572" x2="67" y2="572" stroke="#0f766e" stroke-width="1.3" stroke-dasharray="4,3" marker-end="url(#ret)"/>
  <text x="448" y="567" text-anchor="middle" font-size="9.5" fill="#0f766e">16. Notify Waitlisted Customers / Alert Admins</text>
</svg>
"""
    out_path.write_text(svg, encoding="utf-8")


def generate_all_diagrams(diagrams_dir: Path) -> None:
    """Write all 4 SVG diagrams to the target directory."""
    diagrams_dir.mkdir(parents=True, exist_ok=True)
    write_architecture_svg(diagrams_dir / "architecture_diagram.svg")
    write_use_case_svg(diagrams_dir / "use_case_diagram.svg")
    write_class_svg(diagrams_dir / "class_diagram.svg")
    write_sequence_svg(diagrams_dir / "sequence_diagram.svg")
