from sqlalchemy.engine import make_url


def require_test_database(url: str) -> str:
    """Return the URL only if it points to a database whose name ends in _test."""
    name = make_url(url).database
    if not name or not name.endswith("_test"):
        raise ValueError(f"Test database name must end in _test, got {name!r}")
    return url
