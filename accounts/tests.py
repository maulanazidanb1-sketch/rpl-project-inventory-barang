from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class AuthenticationFlowTests(TestCase):
    def test_registration_redirects_to_inventory_dashboard(self):
        response = self.client.post(reverse("register"), {
            "username": "zee_new",
            "password1": "StockFlow-Pass-12345",
            "password2": "StockFlow-Pass-12345",
        })
        self.assertRedirects(response, reverse("inventory:dashboard"))
        self.assertTrue(get_user_model().objects.filter(username="zee_new").exists())

    def test_login_redirects_to_inventory_dashboard(self):
        user = get_user_model().objects.create_user(
            username="zee_login", password="StockFlow-Pass-12345"
        )
        response = self.client.post(reverse("login"), {
            "username": user.username,
            "password": "StockFlow-Pass-12345",
        })
        self.assertRedirects(response, reverse("inventory:dashboard"))
