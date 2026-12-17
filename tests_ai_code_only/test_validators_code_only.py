"""
Лаб 14, Ажил 2 — ТУРШИЛТ: ЗӨВХӨН КОД (docstring-гүй) AI-д өгч бичүүлсэн тест.
Код гэж юу хийдэг вэ гэдгээр л хүлээлт үүсгэсэн тул 'user@localhost',
'a@b@c.com' зэргийг VALID гэж хүлээдэг — спецификациас зөрсөн.
"""
import pytest

from validators import is_valid_email, password_strength


@pytest.mark.parametrize("email", ["user@example.com", "user@localhost", "a@b@c.com", "user@a"])
def test_email_with_at_returns_true(email):
    assert is_valid_email(email) is True


def test_email_without_at_returns_false():
    assert is_valid_email("userexample.com") is False


def test_test_com_returns_false():
    assert is_valid_email("user@test.com") is False


@pytest.mark.parametrize("pw,expected", [
    ("abc1234", "weak"),
    ("abcd1234", "strong"),
    ("12345678", "medium"),
    ("abcdefgh", "medium"),
])
def test_password_strength_matches_implementation(pw, expected):
    assert password_strength(pw) == expected
