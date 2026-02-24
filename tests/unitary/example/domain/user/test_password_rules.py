import pytest

from src.module.example.domain.user.password_rules import MinLengthPassword


@pytest.mark.parametrize(
    "plain_password,expected",
    [
        ("short", False),
        ("longenough", True),
        ("1234567", False),
        ("12345678", True),
    ],
)
def test_password_min_length_rule(plain_password, expected):
    assert MinLengthPassword.check(plain_password=plain_password) is expected
