import pytest
from validators import is_valid_email, password_strength


# Tests for is_valid_email()

@pytest.mark.parametrize("email, expected", [
    ("user@gmail.com", True),
    ("admin@yahoo.com", True),
    ("user@test.com", False),
    ("admin@test.com", False),
    ("invalidemail.com", False),
    ("user@other.com", True),
    ("", False),
])
def test_is_valid_email(email, expected):
    assert is_valid_email(email) == expected


# Tests for password_strength()

@pytest.mark.parametrize("password, expected", [
    ("abc", "weak"),
    ("1234567", "weak"),
    ("abcdefgh", "medium"),
    ("12345678", "medium"),
    ("abc12345", "strong"),
    ("Password1", "strong"),
    ("1234abcd", "strong"),
    ("", "weak"),
])
def test_password_strength(password, expected):
    assert password_strength(password) == expected
