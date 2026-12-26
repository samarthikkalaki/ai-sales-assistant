import pytest

from tests.database_guard import require_test_database

BASE_URL = "postgresql+psycopg://user:password@localhost:5433/"


def test_name_ending_in_test_is_accepted() -> None:
    url = BASE_URL + "sales_assistant_test"

    assert require_test_database(url) == url


@pytest.mark.parametrize("name", ["sales_assistant", "test_sales", ""])
def test_other_names_are_refused(name: str) -> None:
    with pytest.raises(ValueError, match="_test"):
        require_test_database(BASE_URL + name)
