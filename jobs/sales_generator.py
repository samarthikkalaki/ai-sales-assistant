"""Make repeatable sales data. No database access."""

import math
import random
from collections.abc import Iterator
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from jobs import seed_data as data


class SeedError(Exception):
    """The seed cannot run. The message is safe to show."""


def yesterday_in_india(now: datetime) -> date:
    return now.astimezone(ZoneInfo(data.TIME_ZONE)).date() - timedelta(days=1)


def date_range(end: date) -> tuple[date, date]:
    """Return the first and last day of the data that ends on `end`."""
    after_end = end + timedelta(days=1)
    year = after_end.year - data.YEARS_OF_DATA
    try:
        start = after_end.replace(year=year)
    except ValueError:  # 29 February
        start = after_end.replace(year=year, day=28)
    return start, end


def check_diwali_date(year: int) -> None:
    if year not in data.DIWALI_DATES:
        raise SeedError(f"No Diwali date for {year}. Add it to jobs/seed_data.py.")


def generate_sales(start: date, end: date) -> Iterator[dict[str, object]]:
    """Yield every bill from `start` to `end`, both included.

    The dates are checked here, before the first bill is asked for.
    """
    for year in range(start.year, end.year + 1):
        check_diwali_date(year)
    days = [start + timedelta(days=n) for n in range((end - start).days + 1)]
    return (bill for day in days for store in data.STORES for bill in bills(store, day))


def bills(store: data.Store, day: date) -> Iterator[dict[str, object]]:
    """One store's bills for one day, depending only on the seed and these two."""
    rng = random.Random(f"{data.RANDOM_SEED}:{store.code}:{day.isoformat()}")
    count = bill_count(store, day, rng)
    opening = datetime.combine(day, time(data.OPENING_HOUR))
    open_seconds = (data.CLOSING_HOUR - data.OPENING_HOUR) * 3600
    seconds = sorted(rng.randrange(open_seconds) for _ in range(count))
    for number, second in enumerate(seconds, start=1):
        yield {
            "bill_no": f"{store.code}-{day:%Y%m%d}-{number:04d}",
            "amount": bill_amount(rng),
            "bill_time": opening + timedelta(seconds=second),
            "store_code": store.code,
        }


def bill_count(store: data.Store, day: date, rng: random.Random) -> int:
    years = (day - data.GROWTH_BASE_DATE).days / 365.25
    count = store.weekday_bills * (1 + store.yearly_growth) ** years
    if day.weekday() >= 5:
        count *= data.WEEKEND_FACTOR
    if 0 < (data.DIWALI_DATES[day.year] - day).days <= data.DIWALI_RUSH_DAYS:
        count *= data.DIWALI_FACTOR
    renovating = (day.year, day.month) == data.RENOVATION_YEAR_MONTH
    if renovating and store.code == data.RENOVATION_STORE:
        count *= data.RENOVATION_FACTOR
    variation = data.DAILY_VARIATION
    return round(count * rng.uniform(1 - variation, 1 + variation))


def bill_amount(rng: random.Random) -> int:
    while True:
        amount = round(
            rng.lognormvariate(math.log(data.AMOUNT_MEDIAN), data.AMOUNT_SPREAD)
        )
        if data.AMOUNT_MIN <= amount <= data.AMOUNT_MAX:
            return amount
