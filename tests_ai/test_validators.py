"""validators.py-ийн тестүүд. Хүлээлт бүр docstring дэх СПЕЦИФИКАЦИАС гарна."""
import pytest

from validators import is_valid_email, password_strength


# ---------------------------------------------------------------- is_valid_email
@pytest.mark.parametrize("email", [
    "user@example.com",
    "a@b.co",
    "first.last@mail.example.mn",
])
def test_email_valid(email):
    assert is_valid_email(email) is True


# Дүрэм 1: '@' яг нэг
@pytest.mark.parametrize("email", ["", "userexample.com"])
def test_email_rule1_no_at_sign(email):
    assert is_valid_email(email) is False


@pytest.mark.parametrize("email", ["a@b@example.com", "a@@example.com"])
def test_email_rule1_more_than_one_at_sign(email):
    assert is_valid_email(email) is False


# Дүрэм 2: '@'-ийн дараа дор хаяж нэг '.'
@pytest.mark.parametrize("email", ["user@localhost", "first.last@domain", "user@"])
def test_email_rule2_domain_without_dot(email):
    assert is_valid_email(email) is False


def test_email_rule2_domain_starting_with_dot():
    # Спецификаци зөвхөн '.' байхыг шаарддаг, байрлалыг нь заагаагүй.
    assert is_valid_email("a@.com") is True


# Дүрэм 3: '@'-ийн өмнөх хэсэг хоосон биш
def test_email_rule3_empty_local_part():
    assert is_valid_email("@example.com") is False


# Дүрэм 4: test.com домэйныг хүлээж авахгүй
def test_email_rule4_test_domain_rejected():
    assert is_valid_email("user@test.com") is False


def test_email_rule4_test_domain_uppercase_rejected():
    # Домэйн нэр том, жижиг үсэг ялгадаггүй тул TEST.COM нь мөн test.com.
    assert is_valid_email("A@TEST.COM") is False


@pytest.mark.parametrize("email", ["user@mytest.com", "user@test.com.mn"])
def test_email_rule4_similar_domains_accepted(email):
    assert is_valid_email(email) is True


# ------------------------------------------------------------- password_strength
@pytest.mark.parametrize("pw", ["", "abc", "abc1234", "1234567"])
def test_password_shorter_than_8_is_weak(pw):
    assert password_strength(pw) == "weak"


@pytest.mark.parametrize("pw", ["abcdefgh", "12345678", "!@#$%^&*"])
def test_password_missing_digit_or_letter_is_medium(pw):
    assert password_strength(pw) == "medium"


@pytest.mark.parametrize("pw", ["abcdefg1", "1234567a", "abc123!@#", "нууцүг12"])
def test_password_with_digit_and_letter_is_strong(pw):
    assert password_strength(pw) == "strong"
