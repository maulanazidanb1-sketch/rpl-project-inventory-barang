from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Product(models.Model):
    name = models.CharField("Nama barang", max_length=120)
    sku = models.CharField("Kode barang", max_length=40, unique=True)
    category = models.CharField("Kategori", max_length=80, blank=True)
    stock = models.PositiveIntegerField("Stok", default=0)
    minimum_stock = models.PositiveIntegerField("Batas minimum", default=5)
    unit = models.CharField("Satuan", max_length=20, default="pcs")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.sku} - {self.name}"

    @property
    def is_low_stock(self):
        return self.stock <= self.minimum_stock


class StockTransaction(models.Model):
    IN = "IN"
    OUT = "OUT"
    TYPE_CHOICES = [(IN, "Barang masuk"), (OUT, "Barang keluar")]

    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="transactions")
    transaction_type = models.CharField("Jenis", max_length=3, choices=TYPE_CHOICES)
    quantity = models.PositiveIntegerField("Jumlah", validators=[MinValueValidator(1)])
    note = models.CharField("Catatan", max_length=240, blank=True)
    created_at = models.DateTimeField("Waktu", auto_now_add=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_transaction_type_display()} - {self.product.name} ({self.quantity})"
