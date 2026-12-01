from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.hashers import make_password
from auction_app.models import UserModel, ItemModel, BidModel
from django.utils import timezone
from datetime import timedelta


class AuthorizationTest(TestCase):
    """Security test: role-based access + IDOR prevention"""

    def setUp(self):
        self.client = Client()
        self.admin = UserModel.objects.create(
            username="admin3", email="a@a.com",
            password=make_password("P@ss1234"),
            user_credit=0, is_staff=True,
        )
        self.alice = UserModel.objects.create(
            username="alice", email="al@al.com",
            password=make_password("P@ss1234"), user_credit=500,
        )
        self.bob = UserModel.objects.create(
            username="bob", email="b@b.com",
            password=make_password("P@ss1234"), user_credit=500,
        )
        self.item = ItemModel.objects.create(
            item_name="Item1", owner_name="X", item_description="d",
            item_start_price=10,
            auction_start_date=timezone.now() - timedelta(hours=1),
            auction_end_date=timezone.now() + timedelta(days=1),
        )

    def test_user_cannot_access_admin_view(self):
        self.client.force_login(self.alice)
        # User hitting admin URL — must be blocked (403 or redirect)
        response = self.client.get(reverse("admin_auctions_list"))
        self.assertIn(response.status_code, [302, 403])

    def test_non_staff_cannot_add_item(self):
        self.client.force_login(self.alice)
        response = self.client.post(reverse("admin_add_item"), {
            "itemname": "Hack",
            "ownername": "X",
            "description": "d",
            "startprice": "1",
            "startdate": "2026-01-01T00:00",
            "enddate": "2026-01-02T00:00",
        })
        self.assertIn(response.status_code, [302, 403])
        self.assertFalse(ItemModel.objects.filter(item_name="Hack").exists())

    def test_anonymous_cannot_bid(self):
        response = self.client.post(
            reverse("user_bid", kwargs={"item_id": self.item.id}),
            {"bid_amount": "100"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login/", response.url)

    def test_idor_user_cannot_see_other_users_bids(self):
        """IDOR: /user_view_own_bids only shows the *logged-in* user's bids"""
        BidModel.objects.create(item=self.item, bidder=self.alice.id, bid_amount=50)
        BidModel.objects.create(item=self.item, bidder=self.bob.id, bid_amount=60)

        self.client.force_login(self.alice)
        response = self.client.get(reverse("user_view_own_bids"))
        self.assertEqual(response.status_code, 200)
        # Alice should not see Bob's winning bid data
        self.assertNotIn(b"bob", response.content.lower())

    def test_user_cannot_delete_item(self):
        self.client.force_login(self.alice)
        response = self.client.post(reverse("admin_auctions_list"), {
            "deletesubmit": "1",
            "item_id": self.item.id,
        })
        self.assertIn(response.status_code, [302, 403])
        self.assertTrue(ItemModel.objects.filter(id=self.item.id).exists())