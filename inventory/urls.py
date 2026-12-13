from django.urls import path
from . import views

app_name = "inventory"
urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("barang/", views.product_list, name="product_list"),
    path("barang/tambah/", views.product_create, name="product_create"),
    path("barang/<int:pk>/edit/", views.product_update, name="product_update"),
    path("barang/<int:pk>/hapus/", views.product_delete, name="product_delete"),
    path("transaksi/", views.transaction_list, name="transaction_list"),
    path("transaksi/tambah/", views.transaction_create, name="transaction_create"),
]
