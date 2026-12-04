"""Initial database seeder creating demo Admin, Customer, and Fleet records."""

from __future__ import annotations

from src.models.enums import CarCategory, UserRole
from src.repositories.car_repository import CarRepository
from src.repositories.user_repository import UserRepository
from src.services.auth_service import AuthService
from src.services.car_service import CarService


def seed_initial_data(
    auth_service: AuthService,
    car_service: CarService,
    user_repo: UserRepository,
    car_repo: CarRepository,
) -> None:
    """Populate realistic sample users and vehicles on first launch only."""
    if user_repo.count_users() == 0:
        admin = auth_service.register_user(
            username="admin",
            email="admin@drivesmart.co.nz",
            password="AdminPassword123!",
            role=UserRole.ADMIN,
            full_name="Alex Mercer (Fleet Admin)",
            staff_id="ADM-001",
        )
        auth_service.register_user(
            username="customer",
            email="customer@drivesmart.co.nz",
            password="CustomerPass123!",
            role=UserRole.CUSTOMER,
            full_name="Jordan Taylor",
            driver_license="NZ-DL-884920",
            phone="+64 21 555 0194",
        )
    else:
        admins = user_repo.list_admins()
        admin = admins[0] if admins else None

    if car_repo.count_cars() == 0 and admin is not None:
        sample_cars = [
            (
                "Toyota",
                "Corolla Hybrid",
                2024,
                14200,
                True,
                1,
                30,
                68.0,
                CarCategory.ECONOMY,
                "Hybrid",
                92,
                10000,
            ),
            (
                "Tesla",
                "Model 3",
                2025,
                8400,
                True,
                1,
                21,
                115.0,
                CarCategory.ELECTRIC,
                "Electric",
                99,
                0,
            ),
            ("Mazda", "CX-5", 2023, 28900, True, 2, 30, 89.0, CarCategory.SUV, "Petrol", 74, 20000),
            (
                "Honda",
                "Accord",
                2023,
                31500,
                True,
                1,
                25,
                79.0,
                CarCategory.SEDAN,
                "Hybrid",
                86,
                25000,
            ),
            (
                "BMW",
                "330i",
                2024,
                19800,
                True,
                2,
                14,
                145.0,
                CarCategory.LUXURY,
                "Petrol",
                68,
                15000,
            ),
            (
                "Hyundai",
                "Ioniq 5",
                2024,
                20100,
                False,
                1,
                21,
                110.0,
                CarCategory.ELECTRIC,
                "Electric",
                97,
                10000,
            ),
        ]
        for (
            make,
            model,
            year,
            mileage,
            avail,
            min_d,
            max_d,
            rate,
            cat,
            fuel,
            eco,
            last_srv,
        ) in sample_cars:
            car_service.add_car(
                actor=admin,
                make=make,
                model=model,
                year=year,
                mileage=mileage,
                available_now=avail,
                min_rent_period=min_d,
                max_rent_period=max_d,
                daily_rate=rate,
                category=cat,
                fuel_type=fuel,
                eco_score=eco,
                last_service_mileage=last_srv,
            )
