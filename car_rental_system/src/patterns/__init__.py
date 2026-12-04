"""Design patterns package implementing Singleton, Factory Method, Observer, and Strategy."""

from src.patterns.db_manager import DatabaseManager
from src.patterns.observer import (
    CustomerNotificationObserver,
    EventObserver,
    FleetMaintenanceObserver,
    RentalEventBus,
    WaitlistNotificationObserver,
)
from src.patterns.pricing_strategy import (
    PricingStrategy,
    SmartDynamicPricingStrategy,
    StandardPricingStrategy,
)
from src.patterns.user_factory import AdminCreator, CustomerCreator, UserCreator, UserFactory

__all__ = [
    "AdminCreator",
    "CustomerCreator",
    "CustomerNotificationObserver",
    "DatabaseManager",
    "EventObserver",
    "FleetMaintenanceObserver",
    "PricingStrategy",
    "RentalEventBus",
    "SmartDynamicPricingStrategy",
    "StandardPricingStrategy",
    "UserCreator",
    "UserFactory",
    "WaitlistNotificationObserver",
]
