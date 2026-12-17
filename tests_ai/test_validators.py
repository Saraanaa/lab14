"""
Лаб 14, Ажил 2 — AI-ийн бичсэн нэгжийн тестүүд (ФАЙЛЫГ БҮТНЭЭР нь өгсөн: docstring + код).
Заавар: код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бич.
Тиймээс эдгээр тест нь docstring (спецификаци)-ийг шалгана.
"""
import pytest

from validators import is_valid_email, password_strength


# ---------------------------------------------------------------- is_valid_email
class TestIsValidEmail:
    # --- позитив (спецификаци: '@' яг нэг, домэйнд яг нэг '.', '@'-ийн өмнө хоосон биш, test.com биш)
    @pytest.mark.parametrize("email", [
        "user@example.com",
        "first.last@sub.example.org",
        "a@b.co",
        "user+tag@mail.example.mn",
        "user@my-domain.com",
    ])
    def test_valid_emails_accepted(self, email):
        assert is_valid_email(email) is True

    # --- '@' тэмдэгтийн тоо
    @pytest.mark.parametrize("email", [
        "userexample.com",        # '@' байхгүй
        "a@b@c.com",              # '@' хоёр
    ])
    def test_at_sign_must_be_exactly_one(self, email):
        assert is_valid_email(email) is False

    # --- домэйн хэсэгт дор хаяж нэг '.' (spec 2)
    @pytest.mark.parametrize("email", [
        "user@example",           # '.' байхгүй
        "user@localhost",
    ])
    def test_domain_without_dot_rejected(self, email):
        assert is_valid_email(email) is False

    # --- '@'-ийн өмнөх хэсэг хоосон биш (spec 3)
    def test_local_part_must_not_be_empty(self):
        assert is_valid_email("@example.com") is False

    # --- test.com домэйныг хүлээж авахгүй (spec 4)
    def test_test_com_domain_rejected(self):
        assert is_valid_email("user@test.com") is False

    def test_test_com_subdomain_is_allowed(self):
        # зөвхөн 'test.com' домэйн хориглоно; 'sub.test.com' хориглолтод ороогүй
        assert is_valid_email("user@sub.test.com") is True

    def test_empty_string_rejected(self):
        assert is_valid_email("") is False


# ------------------------------------------------------------- password_strength
class TestPasswordStrength:
    # --- weak: урт < 8 (spec)
    @pytest.mark.parametrize("pw", ["abc1234", "a1", "Ab1!xyz"])
    def test_short_password_is_weak(self, pw):
        assert password_strength(pw) == "weak"

    # --- strong: >= 8, тоо БА үсэг
    @pytest.mark.parametrize("pw", ["abcd1234", "Password1", "12345678a"])
    def test_long_with_letter_and_digit_is_strong(self, pw):
        assert password_strength(pw) == "strong"

    # --- medium: >= 8, тоо ЭСВЭЛ үсэг дутуу
    def test_long_digits_only_is_medium(self):
        assert password_strength("12345678") == "medium"

    def test_long_letters_only_is_medium(self):
        assert password_strength("abcdefgh") == "medium"

    # --- уртын зааг яг 8 (boundary)
    def test_length_exactly_eight_is_not_weak(self):
        assert password_strength("abcd1234") != "weak"
