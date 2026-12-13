from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Product, StockTransaction


class InventoryFlowTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="zee", password="test-password-123")
        self.product = Product.objects.create(
            name="Kertas A4", sku="KRT-A4", category="ATK", stock=10,
            minimum_stock=10, unit="rim",
        )
        self.client.force_login(self.user)

    def test_dashboard_shows_inventory_summary(self):
        response = self.client.get(reverse("inventory:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Kertas A4")
        self.assertContains(response, "10")

    def test_stock_increases_after_incoming_transaction(self):
        response = self.client.post(reverse("inventory:transaction_create"), {
            "product_name": self.product.name, "transaction_type": StockTransaction.IN,
            "quantity": 5, "note": "Pembelian",
        })
        self.assertRedirects(response, reverse("inventory:transaction_list"))
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 15)
        self.assertEqual(StockTransaction.objects.count(), 1)

    def test_stock_decreases_after_outgoing_transaction(self):
        response = self.client.post(reverse("inventory:transaction_create"), {
            "product_name": self.product.name, "transaction_type": StockTransaction.OUT,
            "quantity": 4, "note": "Pemakaian",
        })
        self.assertRedirects(response, reverse("inventory:transaction_list"))
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 6)

    def test_outgoing_transaction_cannot_exceed_available_stock(self):
        response = self.client.post(reverse("inventory:transaction_create"), {
            "product_name": self.product.name, "transaction_type": StockTransaction.OUT,
            "quantity": 11, "note": "Melebihi stok",
        })
        self.assertEqual(response.status_code, 200)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 10)
        self.assertEqual(StockTransaction.objects.count(), 0)
        self.assertContains(response, "Jumlah keluar melebihi stok")

    def test_new_product_is_created_by_incoming_transaction(self):
        response = self.client.post(reverse("inventory:transaction_create"), {
            "product_name": "Kopi Arabika", "transaction_type": StockTransaction.IN,
            "quantity": 3, "note": "Stok awal",
        })
        self.assertRedirects(response, reverse("inventory:transaction_list"))
        product = Product.objects.get(name="Kopi Arabika")
        self.assertEqual(product.stock, 3)
        self.assertTrue(product.sku.startswith("AUTO-"))
        self.assertEqual(StockTransaction.objects.filter(product=product).count(), 1)

    def test_unknown_product_cannot_be_used_for_outgoing_transaction(self):
        response = self.client.post(reverse("inventory:transaction_create"), {
            "product_name": "Barang Baru", "transaction_type": StockTransaction.OUT,
            "quantity": 1, "note": "Keluar",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Product.objects.filter(name="Barang Baru").exists())
        self.assertContains(response, "Barang belum terdaftar")

    def test_product_can_be_created(self):
        response = self.client.post(reverse("inventory:product_create"), {
            "name": "Pulpen", "sku": "PLP-01", "category": "ATK",
            "stock": 20, "minimum_stock": 3, "unit": "pcs",
        })
        self.assertRedirects(response, reverse("inventory:product_list"))
        self.assertTrue(Product.objects.filter(sku="PLP-01", stock=20).exists())

    def test_product_can_be_updated(self):
        response = self.client.post(reverse("inventory:product_update", args=[self.product.pk]), {
            "name": "Kertas A4 Premium", "sku": "KRT-A4", "category": "ATK",
            "stock": 10, "minimum_stock": 2, "unit": "rim",
        })
        self.assertRedirects(response, reverse("inventory:product_list"))
        self.product.refresh_from_db()
        self.assertEqual(self.product.name, "Kertas A4 Premium")

    def test_product_can_be_deleted_without_transactions(self):
        response = self.client.post(reverse("inventory:product_delete", args=[self.product.pk]))
        self.assertRedirects(response, reverse("inventory:product_list"))
        self.assertFalse(Product.objects.filter(pk=self.product.pk).exists())
    def test_inventory_pages_require_login(self):
        self.client.logout()
        response = self.client.get(reverse("inventory:dashboard"))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('inventory:dashboard')}")



