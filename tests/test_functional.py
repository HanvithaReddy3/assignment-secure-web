from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.hashers import make_password
from auction_app.models import UserModel, ItemModel, BidModel
from django.utils import timezone
from datetime import timedelta

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.hashers import make_password
from auction_app.models import UserModel, ItemModel, BidModel
from django.utils import timezone
from datetime import timedelta


class SignupLoginFunctionalTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.signup_url = reverse("signup_page")     
        self.login_url  = reverse("login_page")

    def test_signup_creates_user(self):
        response = self.client.post(self.signup_url, {
            "username": "testuser",
            "email": "test@example.com",
            "password": "StrongP@ss123",
            "confirm_password": "StrongP@ss123",
            "user_credit": 100,
        })
        self.assertIn(response.status_code, [200, 302])
        self.assertTrue(UserModel.objects.filter(username="testuser").exists())

    def test_login_valid_credentials(self):
        UserModel.objects.create(
            username="alice", email="alice@example.com",
            password=make_password("StrongP@ss123"), user_credit=50,
        )
        response = self.client.post(self.login_url,
                                    {"username": "alice", "password": "StrongP@ss123"})
        self.assertEqual(response.status_code, 302)

    def test_login_invalid_credentials(self):
        UserModel.objects.create(
            username="bob", email="bob@example.com",
            password=make_password("StrongP@ss123"), user_credit=50,
        )
        response = self.client.post(self.login_url,
                                    {"username": "bob", "password": "WrongPassword"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Invalid Credentials")

    def test_duplicate_username_rejected(self):
        UserModel.objects.create(
            username="dup", email="a@a.com",
            password=make_password("x"), user_credit=0,
        )
        response = self.client.post(self.signup_url, {
            "username": "dup", "email": "b@b.com",
            "password": "StrongP@ss123",
            "confirm_password": "StrongP@ss123",
            "user_credit": 0,
        })
        self.assertEqual(UserModel.objects.filter(username="dup").count(), 1)


class AuctionCRUDFunctionalTest(TestCase):
    """Functional test: admin creates/updates/deletes auctions"""

    def setUp(self):
        self.client = Client()
        self.admin = UserModel.objects.create(
            username="admin",
            email="admin@example.com",
            password=make_password("AdminP@ss1"),
            user_credit=0,
            is_staff=True,
        )
        self.client.force_login(self.admin)

    def test_admin_create_item(self):
        response = self.client.post(reverse("admin_add_item"), {
            "itemname": "Vintage Watch",
            "ownername": "John",
            "description": "A classic watch",
            "startprice": "100.00",
            "startdate": (timezone.now() - timedelta(days=1)).strftime("%Y-%m-%dT%H:%M"),
            "enddate": (timezone.now() + timedelta(days=2)).strftime("%Y-%m-%dT%H:%M"),
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(ItemModel.objects.filter(item_name="Vintage Watch").exists())

    def test_admin_update_item(self):
        item = ItemModel.objects.create(
            item_name="Old",
            owner_name="X",
            item_description="desc",
            item_start_price=10,
            auction_start_date=timezone.now() - timedelta(days=1),
            auction_end_date=timezone.now() + timedelta(days=2),
        )
        response = self.client.post(
            reverse("admin_add_item_with_id", kwargs={"item_id": item.id}),
            {
                "itemname": "New Name",
                "ownername": "X",
                "description": "desc",
                "startprice": "10",
                "startdate": item.auction_start_date.strftime("%Y-%m-%dT%H:%M"),
                "enddate": item.auction_end_date.strftime("%Y-%m-%dT%H:%M"),
            },
        )
        self.assertEqual(response.status_code, 302)
        item.refresh_from_db()
        self.assertEqual(item.item_name, "New Name")

    def test_admin_delete_item(self):
        item = ItemModel.objects.create(
            item_name="ToDelete",
            owner_name="X",
            item_description="d",
            item_start_price=5,
            auction_start_date=timezone.now() + timedelta(days=1),
            auction_end_date=timezone.now() + timedelta(days=2),
        )
        response = self.client.post(reverse("admin_auctions_list"), {
            "deletesubmit": "1",
            "item_id": item.id,
        })
        self.assertEqual(response.status_code, 302)
        self.assertFalse(ItemModel.objects.filter(id=item.id).exists())


class BiddingFunctionalTest(TestCase):
    """Functional test: bidding business rules"""

    def setUp(self):
        self.client = Client()
        self.user = UserModel.objects.create(
            username="bidder",
            email="b@b.com",
            password=make_password("P@ss1234"),
            user_credit=500,
        )
        self.client.force_login(self.user)
        self.item = ItemModel.objects.create(
            item_name="Phone",
            owner_name="X",
            item_description="d",
            item_start_price=100,
            auction_start_date=timezone.now() - timedelta(hours=1),
            auction_end_date=timezone.now() + timedelta(days=1),
        )

    def test_bid_below_start_price_rejected(self):
        self.client.post(
            reverse("user_bid", kwargs={"item_id": self.item.id}),
            {"bid_amount": "50"},
        )
        self.assertEqual(BidModel.objects.filter(item=self.item).count(), 0)

    def test_valid_bid_accepted(self):
        self.client.post(
            reverse("user_bid", kwargs={"item_id": self.item.id}),
            {"bid_amount": "150"},
        )
        self.assertEqual(BidModel.objects.filter(item=self.item).count(), 1)

    def test_bid_higher_than_current_required(self):
        BidModel.objects.create(item=self.item, bidder=self.user.id, bid_amount=200)
        self.client.post(
            reverse("user_bid", kwargs={"item_id": self.item.id}),
            {"bid_amount": "180"},
        )
        self.assertEqual(BidModel.objects.filter(item=self.item).count(), 1)


class RoleSeparationTest(TestCase):
    """Functional test: two roles with different privileges"""

    def setUp(self):
        self.client = Client()
        self.admin = UserModel.objects.create(
            username="admin2",
            email="a@a.com",
            password=make_password("P@ss1234"),
            user_credit=0,
            is_staff=True,
        )
        self.user = UserModel.objects.create(
            username="user2",
            email="u@u.com",
            password=make_password("P@ss1234"),
            user_credit=100,
        )

    def test_admin_can_access_admin_list(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("admin_auctions_list"))
        self.assertEqual(response.status_code, 200)

    def test_anonymous_redirected_from_protected(self):
        response = self.client.get(reverse("user_auctions_list"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login/", response.url)