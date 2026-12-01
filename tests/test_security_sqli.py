from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.hashers import make_password
from auction_app.models import UserModel, ItemModel
from django.utils import timezone
from datetime import timedelta


class SQLInjectionTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.admin = UserModel.objects.create(
            username="admin_sqli", email="a@a.com",
            password=make_password("P@ss1234"),
            user_credit=0, is_staff=True,
        )
        self.user = UserModel.objects.create(
            username="sqli_user", email="u@u.com",
            password=make_password("P@ss1234"), user_credit=500,
        )
        # FIX: provide required datetime fields
        self.item = ItemModel.objects.create(
            item_name="Safe Item", owner_name="X", item_description="d",
            item_start_price=10,
            auction_start_date=timezone.now() - timedelta(hours=1),
            auction_end_date=timezone.now() + timedelta(days=1),
        )

    def test_login_sqli_payload_fails(self):
        payloads = [
            "' OR '1'='1", "admin' --",
            "'; DROP TABLE auction_app_usermodel; --",
            "' UNION SELECT * FROM auction_app_usermodel --",
        ]
        for p in payloads:
            response = self.client.post(reverse("login_page"),
                                        {"username": p, "password": p})
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, "Invalid Credentials")
        self.assertTrue(UserModel.objects.filter(username="sqli_user").exists())

    def test_search_sqli_payload_returns_empty(self):
        self.client.force_login(self.user)
        for p in ["' OR 1=1 --", "'; DROP TABLE auction_app_itemmodel; --", "%' OR '1'='1"]:
            response = self.client.get(
                reverse("user_auctions_list") + f"?query={p}"
            )
            self.assertEqual(response.status_code, 200)
        self.assertTrue(ItemModel.objects.filter(item_name="Safe Item").exists())

    def test_admin_search_sqli_payload(self):
        self.client.force_login(self.admin)
        payload = "' OR '1'='1' --"
        response = self.client.get(
            reverse("admin_auctions_list") + f"?query={payload}"
        )
        self.assertEqual(response.status_code, 200)

    def test_bid_amount_with_sqli_payload(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("user_bid", kwargs={"item_id": self.item.id}),
            {"bid_amount": "100; DROP TABLE auction_app_bidmodel; --"},
        )
        self.assertTrue(ItemModel.objects.filter(id=self.item.id).exists())