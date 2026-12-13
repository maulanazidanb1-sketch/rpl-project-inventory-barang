from django.contrib import admin
from .models import Product, StockTransaction


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("sku", "name", "category", "stock", "minimum_stock", "unit")
    search_fields = ("sku", "name", "category")


@admin.register(StockTransaction)
class StockTransactionAdmin(admin.ModelAdmin):
    list_display = ("created_at", "product", "transaction_type", "quantity", "created_by")
    list_filter = ("transaction_type", "created_at")
