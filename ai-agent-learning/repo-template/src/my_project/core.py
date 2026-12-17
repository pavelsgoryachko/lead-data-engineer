"""Example module: keep pure logic separate from I/O so it is easy to test."""


def normalize_status(value: str) -> str:
    """Return a canonical lower-case status, e.g. ' SHIPPED ' -> 'shipped'."""
    return value.strip().lower()
