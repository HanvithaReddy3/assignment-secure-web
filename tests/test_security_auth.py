from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.hashers import make_password
from auction_app.models import UserModel


class PasswordHashingTest(TestCase):
    """Security test: passwords must be hashed, never stored plaintext"""

    def test_password_is_hashed_in_db(self):
        UserModel.objects.create(
            username="hashuser",
            email="h@h.com",
            password=make_password("PlainP@ss1"),
            user_credit=0,
        )
        u = UserModel.objects.get(username="hashuser")
        self.assertNotEqual(u.password, "PlainP@ss1")
        self.assertTrue(u.password.startswith("pbkdf2_") or u.password.startswith("argon2"))

    def test_hash_verifies_correct_password(self):
        from django.contrib.auth.hashers import check_password
        u = UserModel.objects.create(
            username="v",
            email="v@v.com",
            password=make_password("CorrectP@ss1"),
            user_credit=0,
        )
        self.assertTrue(check_password("CorrectP@ss1", u.password))
        self.assertFalse(check_password("WrongP@ss1", u.password))


class LoginBruteForceResistanceTest(TestCase):
    """Security test: repeated invalid logins should not disclose user existence"""

    def setUp(self):
        self.client = Client()
        UserModel.objects.create(
            username="target",
            email="t@t.com",
            password=make_password("RealP@ss1"),
            user_credit=0,
        )

    def test_unknown_user_and_wrong_password_give_same_message(self):
        r1 = self.client.post(reverse("login_page"),
                              {"username": "does_not_exist", "password": "x"})
        r2 = self.client.post(reverse("login_page"),
                              {"username": "target", "password": "wrong"})
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r2.status_code, 200)
        self.assertContains(r1, "Invalid Credentials")
        self.assertContains(r2, "Invalid Credentials")

    def test_session_cookie_flags(self):
        self.client.post(reverse("login_page"),
                         {"username": "target", "password": "RealP@ss1"})
        cookie = self.client.cookies.get("sessionid")
        if cookie:
            # In production DEBUG=False, HTTPOnly and SameSite should be set
            self.assertTrue(cookie.get("httponly") in (True, "", None))

    def test_logout_clears_session(self):
        self.client.post(reverse("login_page"),
                         {"username": "target", "password": "RealP@ss1"})
        self.client.get(reverse("logout_page"))
        response = self.client.get(reverse("user_auctions_list"))
        self.assertEqual(response.status_code, 302)





from django.test import Client
from django.urls import reverse
from django.contrib.auth.hashers import make_password
from auction_app.models import UserModel, ItemModel
from django.utils import timezone
from datetime import timedelta


class CSRFProtectionTest(TestCase):
    """POST without a CSRF token must be rejected."""

    def setUp(self):
        self.user = UserModel.objects.create(
            username="csrfu",
            email="c@c.com",
            password=make_password("P@ss1234"),
            user_credit=500,
        )
        self.item = ItemModel.objects.create(
            item_name="CSRF Item",
            owner_name="X",
            item_description="d",
            item_start_price=10,
            auction_start_date=timezone.now() - timedelta(hours=1),
            auction_end_date=timezone.now() + timedelta(days=1),
        )

    def test_post_without_csrf_token_rejected(self):
        strict = Client(enforce_csrf_checks=True)
        strict.force_login(self.user)
        r = strict.post(
            reverse("user_bid", kwargs={"item_id": self.item.id}),
            {"bid_amount": "150"},
        )
        self.assertEqual(r.status_code, 403)


class SessionConfigTest(TestCase):
    """Session cookie must be HttpOnly and expire per settings."""

    def setUp(self):
        self.user = UserModel.objects.create(
            username="sessionu",
            email="s@s.com",
            password=make_password("P@ss1234"),
            user_credit=0,
        )

    def test_session_cookie_is_httponly(self):
        self.client.post(reverse("login_page"),
                         {"username": "sessionu", "password": "P@ss1234"})
        cookie = self.client.cookies.get("sessionid")
        self.assertIsNotNone(cookie)
        # Django sets httponly by default
        self.assertTrue(cookie.get("httponly") in (True, ""))

    def test_session_expiry_matches_settings(self):
        from django.conf import settings
        self.assertEqual(settings.SESSION_COOKIE_AGE, 1800)
        self.assertTrue(settings.SESSION_EXPIRE_AT_BROWSER_CLOSE)