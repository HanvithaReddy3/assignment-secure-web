from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.hashers import make_password
from auction_app.models import UserModel, ItemModel
from django.utils import timezone
from datetime import timedelta


class XSSTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.admin = UserModel.objects.create(
            username="adminx", email="a@a.com",
            password=make_password("P@ss1234"),
            user_credit=0, is_staff=True,
        )
        self.user = UserModel.objects.create(
            username="xuser", email="x@x.com",
            password=make_password("P@ss1234"), user_credit=500,
        )
        self.client.force_login(self.admin)

    def test_stored_xss_in_item_name_is_escaped(self):
        payload = "<script>alert('xss')</script>"
        self.client.post(reverse("admin_add_item"), {
            "itemname": payload,
            "ownername": "X",
            "description": "d",
            "startprice": "10",
            "startdate": (timezone.now() - timedelta(days=1)).strftime("%Y-%m-%dT%H:%M"),
            "enddate": (timezone.now() + timedelta(days=1)).strftime("%Y-%m-%dT%H:%M"),
        })
        self.client.force_login(self.user)
        response = self.client.get(reverse("user_auctions_list"))

        self.assertNotContains(response, payload)
        self.assertContains(response, "&lt;script&gt;")

    def test_search_xss_reflected_is_escaped(self):
        self.client.force_login(self.user)
        payload = "<img src=x onerror=alert(1)>"
        response = self.client.get(
            reverse("user_auctions_list") + f"?query={payload}"
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, payload)