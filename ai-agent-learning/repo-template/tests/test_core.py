import pytest

from my_project.core import normalize_status


@pytest.mark.parametrize(("raw", "expected"), [(" SHIPPED ", "shipped"), ("pending", "pending")])
def test_normalize_status(raw: str, expected: str) -> None:
    assert normalize_status(raw) == expected
