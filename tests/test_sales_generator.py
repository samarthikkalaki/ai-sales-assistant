import re
from collections import Counter
from datetime import UTC, date, datetime, time
from statistics import mean

import pytest

from jobs.sales_generator import (
    SeedError,
    date_range,
    generate_sales,
    yesterday_in_india,
)


def daily_counts(store: str, start: date, end: date) -> dict[date, int]:
    return Counter(
        row["bill_time"].date()
        for row in generate_sales(start, end)
        if row["store_code"] == store
    )


def average(store: str, start: date, end: date) -> float:
    return mean(daily_counts(store, start, end).values())


def test_weekends_have_about_40_percent_more_bills() -> None:
    counts = daily_counts("E101", date(2025, 2, 3), date(2025, 3, 30))
    weekend = mean(n for day, n in counts.items() if day.weekday() >= 5)
    weekday = mean(n for day, n in counts.items() if day.weekday() < 5)
    assert 1.3 < weekend / weekday < 1.5


def test_14_days_before_diwali_have_about_80_percent_more_bills() -> None:
    rush = average("E101", date(2025, 10, 6), date(2025, 10, 19))
    normal = average("E101", date(2025, 9, 8), date(2025, 9, 21))
    assert 1.65 < rush / normal < 1.95


def test_diwali_day_itself_is_a_normal_day() -> None:
    diwali = date(2025, 10, 20)
    eve = daily_counts("E103", date(2025, 10, 13), date(2025, 10, 13))
    day = daily_counts("E103", diwali, diwali)
    assert day[diwali] < 0.7 * eve[date(2025, 10, 13)]


def test_e103_drops_in_june_2026_and_recovers() -> None:
    may = average("E103", date(2026, 5, 1), date(2026, 5, 31))
    june = average("E103", date(2026, 6, 1), date(2026, 6, 30))
    july = average("E103", date(2026, 7, 1), date(2026, 7, 31))
    assert 0.6 < june / may < 0.7
    assert 0.95 < july / may < 1.07


def test_e102_shrinks_while_other_stores_grow() -> None:
    def change(store: str) -> float:
        before = average(store, date(2024, 3, 1), date(2024, 3, 31))
        after = average(store, date(2026, 3, 1), date(2026, 3, 31))
        return after / before

    assert 0.87 < change("E102") < 0.93
    assert 1.17 < change("E101") < 1.25


def test_amounts_are_in_range_and_mostly_1000_to_3000() -> None:
    amounts = [
        row["amount"] for row in generate_sales(date(2025, 1, 1), date(2025, 1, 31))
    ]
    assert all(isinstance(amount, int) for amount in amounts)
    assert min(amounts) >= 300
    assert max(amounts) <= 15_000
    usual = sum(1_000 <= amount <= 3_000 for amount in amounts)
    assert usual / len(amounts) >= 0.6


def test_bill_times_and_numbers_follow_the_format() -> None:
    rows = list(generate_sales(date(2025, 1, 1), date(2025, 1, 3)))
    sequence: Counter[str] = Counter()
    for row in rows:
        assert time(11) <= row["bill_time"].time() <= time(21)
        assert row["bill_time"].tzinfo is None
        prefix = f"{row['store_code']}-{row['bill_time']:%Y%m%d}"
        sequence[prefix] += 1
        assert row["bill_no"] == f"{prefix}-{sequence[prefix]:04d}"
        assert re.fullmatch(r"E10[1-4]-\d{8}-\d{4}", row["bill_no"])
    assert len({row["bill_no"] for row in rows}) == len(rows)
    assert len(sequence) == 4 * 3


def test_missing_diwali_date_fails_before_any_row_is_made() -> None:
    with pytest.raises(SeedError, match="2028"):
        generate_sales(date(2027, 12, 31), date(2028, 1, 1))


@pytest.mark.parametrize(
    ("end", "start"),
    [
        (date(2026, 12, 25), date(2024, 12, 26)),
        (date(2026, 12, 31), date(2025, 1, 1)),
        (date(2028, 2, 28), date(2026, 2, 28)),
    ],
)
def test_range_covers_two_years(end: date, start: date) -> None:
    assert date_range(end) == (start, end)


def test_default_end_date_is_yesterday_in_india() -> None:
    # 19:00 UTC on 25 December is already 00:30 on 26 December in India.
    now = datetime(2026, 12, 25, 19, 0, tzinfo=UTC)
    assert yesterday_in_india(now) == date(2026, 12, 25)
