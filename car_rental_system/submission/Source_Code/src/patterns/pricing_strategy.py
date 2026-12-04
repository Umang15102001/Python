"""Strategy pattern: Pluggable rental fee and dynamic pricing algorithms."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date, timedelta

from src.config import (
    ADD_ON_DAILY_RATES,
    LONG_TERM_DISCOUNT_DAYS,
    LONG_TERM_DISCOUNT_RATE,
    LOYALTY_DISCOUNT_RATE,
    LOYALTY_DISCOUNT_THRESHOLD,
    TAX_RATE,
    WEEKEND_SURGE_MULTIPLIER,
)
from src.models.booking import FeeBreakdown
from src.models.car import Car


class PricingStrategy(ABC):
    """Abstract strategy interface for calculating itemized rental fees."""

    @abstractmethod
    def calculate_fee(
        self,
        car: Car,
        start_date: date,
        end_date: date,
        add_ons: list[str] | None = None,
        customer_loyalty_points: int = 0,
    ) -> FeeBreakdown:
        """Compute and return a detailed FeeBreakdown for the requested booking."""


def _compute_add_on_charges(duration_days: int, add_ons: list[str]) -> tuple[float, list[str]]:
    """Calculate total add-on costs and descriptive notes."""
    total = 0.0
    notes: list[str] = []
    for item in add_ons:
        rate = ADD_ON_DAILY_RATES.get(item)
        if rate is not None:
            cost = round(rate * duration_days, 2)
            total += cost
            notes.append(f"Add-on '{item}': ${rate:.2f}/day x {duration_days}d = ${cost:.2f}")
    return round(total, 2), notes


class StandardPricingStrategy(PricingStrategy):
    """Flat daily-rate pricing strategy with add-on charges and GST."""

    def calculate_fee(
        self,
        car: Car,
        start_date: date,
        end_date: date,
        add_ons: list[str] | None = None,
        customer_loyalty_points: int = 0,
    ) -> FeeBreakdown:
        duration = (end_date - start_date).days + 1
        base_fee = round(car.daily_rate * duration, 2)
        add_on_fee, notes = _compute_add_on_charges(duration, add_ons or [])
        subtotal = base_fee + add_on_fee
        tax_amount = round(subtotal * TAX_RATE, 2)
        total_fee = round(subtotal + tax_amount, 2)
        notes.insert(0, f"Base rate: ${car.daily_rate:.2f}/day x {duration}d = ${base_fee:.2f}")
        notes.append(f"GST ({int(TAX_RATE * 100)}%): ${tax_amount:.2f}")
        return FeeBreakdown(
            duration_days=duration,
            base_fee=base_fee,
            dynamic_adjustment=0.0,
            add_on_fee=add_on_fee,
            discount_amount=0.0,
            tax_amount=tax_amount,
            total_fee=total_fee,
            notes=tuple(notes),
        )


class SmartDynamicPricingStrategy(PricingStrategy):
    """Innovative pricing engine combining weekend surge, multi-day & loyalty discounts."""

    def calculate_fee(
        self,
        car: Car,
        start_date: date,
        end_date: date,
        add_ons: list[str] | None = None,
        customer_loyalty_points: int = 0,
    ) -> FeeBreakdown:
        duration = (end_date - start_date).days + 1
        base_fee = round(car.daily_rate * duration, 2)
        notes: list[str] = [f"Base rate: ${car.daily_rate:.2f}/day x {duration}d = ${base_fee:.2f}"]

        # Count weekend/high-demand days (Fri=4, Sat=5, Sun=6)
        weekend_days = 0
        for offset in range(duration):
            if (start_date + timedelta(days=offset)).weekday() in (4, 5, 6):
                weekend_days += 1

        dynamic_adjustment = 0.0
        if weekend_days > 0:
            surge_per_day = car.daily_rate * (WEEKEND_SURGE_MULTIPLIER - 1.0)
            dynamic_adjustment = round(surge_per_day * weekend_days, 2)
            notes.append(
                f"Weekend demand adjustment ({weekend_days}d @ +15%): +${dynamic_adjustment:.2f}"
            )

        add_on_fee, add_on_notes = _compute_add_on_charges(duration, add_ons or [])
        notes.extend(add_on_notes)

        discount_amount = 0.0
        adjusted_rental = base_fee + dynamic_adjustment
        if duration >= LONG_TERM_DISCOUNT_DAYS:
            long_term_disc = round(adjusted_rental * LONG_TERM_DISCOUNT_RATE, 2)
            discount_amount += long_term_disc
            notes.append(f"Long-term rental discount (7+ days, -10%): -${long_term_disc:.2f}")

        if customer_loyalty_points >= LOYALTY_DISCOUNT_THRESHOLD:
            loyalty_disc = round(adjusted_rental * LOYALTY_DISCOUNT_RATE, 2)
            discount_amount += loyalty_disc
            notes.append(f"Loyalty tier discount (100+ pts, -5%): -${loyalty_disc:.2f}")

        discount_amount = round(discount_amount, 2)
        subtotal = max(0.0, adjusted_rental + add_on_fee - discount_amount)
        tax_amount = round(subtotal * TAX_RATE, 2)
        total_fee = round(subtotal + tax_amount, 2)
        notes.append(f"GST ({int(TAX_RATE * 100)}%): ${tax_amount:.2f}")

        return FeeBreakdown(
            duration_days=duration,
            base_fee=base_fee,
            dynamic_adjustment=dynamic_adjustment,
            add_on_fee=add_on_fee,
            discount_amount=discount_amount,
            tax_amount=tax_amount,
            total_fee=total_fee,
            notes=tuple(notes),
        )
