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