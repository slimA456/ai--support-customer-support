
import pytest

from business_rules import can_cancel_order


@pytest.mark.parametrize(
    "status, expected",
    [
        ("pending", True),
        ("processing", True),
        ("shipped", False),
        ("delivered", False),
        ("cancelled", False),
        ("unknown", False),
        ("", False),
    ]
)
def test_cancellation_eligibility(status, expected):

    result = can_cancel_order(status)

    assert result is expected
