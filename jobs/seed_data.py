"""The fixed values that define the dummy sales data (feature spec 02)."""

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Store:
    code: str
    name: str
    city: str
    weekday_bills: int  # on GROWTH_BASE_DATE
    yearly_growth: float


STORES = (
    Store("E101", "Koregaon Park", "Pune", 45, 0.10),
    Store("E102", "Hinjewadi", "Pune", 30, -0.05),
    Store("E103", "Bandra", "Mumbai", 55, 0.10),
    Store("E104", "Jubilee Hills", "Hyderabad", 35, 0.10),
)
STORE_ROWS = tuple(
    {
        "site_code": store.code,
        "site_name": store.name,
        "city": store.city,
        "is_active": True,
    }
    for store in STORES
)

RANDOM_SEED = 2024
TIME_ZONE = "Asia/Kolkata"
YEARS_OF_DATA = 2
GROWTH_BASE_DATE = date(2024, 1, 1)

WEEKEND_FACTOR = 1.4
DIWALI_FACTOR = 1.8
DIWALI_RUSH_DAYS = 14  # the days before Diwali, not Diwali itself
DIWALI_DATES = {
    day.year: day
    for day in (
        date(2024, 11, 1),
        date(2025, 10, 20),
        date(2026, 11, 8),
        date(2027, 10, 29),
    )
}

RENOVATION_STORE = "E103"
RENOVATION_YEAR_MONTH = (2026, 6)
RENOVATION_FACTOR = 0.65

DAILY_VARIATION = 0.08  # up or down

AMOUNT_MIN = 300
AMOUNT_MAX = 15_000
AMOUNT_MEDIAN = 1_750
AMOUNT_SPREAD = 0.5  # sigma of the log-normal distribution

OPENING_HOUR = 11
CLOSING_HOUR = 21
