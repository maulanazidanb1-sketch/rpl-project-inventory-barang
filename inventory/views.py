from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import F, Sum
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.text import slugify

from .forms import ProductForm, StockTransactionForm
from .models import Product, StockTransaction


def _new_product_sku(name):
    base = slugify(name).replace("-", "").upper()[:32] or "BARANG"
    stem = f"AUTO-{base}"[:40]
    sku = stem
    suffix_number = 2
    while Product.objects.filter(sku=sku).exists():
        suffix = f"-{suffix_number}"
        sku = f"{stem[:40 - len(suffix)]}{suffix}"
        suffix_number += 1
    return sku


@login_required
def dashboard(request):
    products = Product.objects.all()
    context = {
        "product_count": products.count(),
        "low_stock_count": products.filter(stock__lte=F("minimum_stock")).count(),
        "total_stock": products.aggregate(total=Sum("stock"))["total"] or 0,
        "recent_transactions": StockTransaction.objects.select_related("product", "created_by")[:8],
        "low_stock_products": products.filter(stock__lte=F("minimum_stock"))[:8],
    }
    return render(request, "inventory/dashboard.html", context)


@login_required
def product_list(request):
    query = request.GET.get("q", "").strip()
    products = Product.objects.all()
    if query:
        products = products.filter(name__icontains=query) | products.filter(sku__icontains=query)
    return render(request, "inventory/product_list.html", {"products": products, "query": query})


@login_required
def product_create(request):
    form = ProductForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Barang berhasil ditambahkan.")
        return redirect("inventory:product_list")
    return render(request, "inventory/product_form.html", {"form": form, "title": "Tambah barang"})


@login_required
def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(request.POST or None, instance=product)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Data barang berhasil diperbarui.")
        return redirect("inventory:product_list")
    return render(request, "inventory/product_form.html", {"form": form, "title": "Edit barang"})


@login_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        try:
            product.delete()
            messages.success(request, "Barang berhasil dihapus.")
        except ProtectedError:
            messages.error(request, "Barang yang sudah memiliki transaksi tidak dapat dihapus.")
        return redirect("inventory:product_list")
    return render(request, "inventory/product_confirm_delete.html", {"product": product})


@login_required
def transaction_list(request):
    items = StockTransaction.objects.select_related("product", "created_by")
    return render(request, "inventory/transaction_list.html", {"transactions": items[:100]})


@login_required
def transaction_create(request):
    form = StockTransactionForm(request.POST or None)
    product_options = Product.objects.order_by("name")
    if request.method == "POST" and form.is_valid():
        name = form.cleaned_data["product_name"]
        transaction_type = form.cleaned_data["transaction_type"]
        quantity = form.cleaned_data["quantity"]
        note = form.cleaned_data["note"]
        with transaction.atomic():
            product = Product.objects.filter(name__iexact=name).first()
            is_new_product = product is None
            if is_new_product and transaction_type == StockTransaction.OUT:
                form.add_error("product_name", "Barang belum terdaftar. Catat barang masuk terlebih dahulu.")
            else:
                if is_new_product:
                    product = Product.objects.create(
                        name=name,
                        sku=_new_product_sku(name),
                        stock=0,
                    )
                else:
                    product = Product.objects.select_for_update().get(pk=product.pk)

                if transaction_type == StockTransaction.OUT and product.stock < quantity:
                    form.add_error("quantity", "Jumlah keluar melebihi stok yang tersedia.")
                else:
                    if transaction_type == StockTransaction.IN:
                        Product.objects.filter(pk=product.pk).update(stock=F("stock") + quantity)
                    else:
                        Product.objects.filter(pk=product.pk).update(stock=F("stock") - quantity)
                    StockTransaction.objects.create(
                        product=product,
                        transaction_type=transaction_type,
                        quantity=quantity,
                        note=note,
                        created_by=request.user,
                    )
                    message = "Transaksi tersimpan dan stok sudah diperbarui."
                    if is_new_product:
                        message = "Barang baru dibuat dan transaksi masuk berhasil dicatat."
                    messages.success(request, message)
                    return redirect("inventory:transaction_list")
    return render(request, "inventory/transaction_form.html", {
        "form": form,
        "product_options": product_options,
    })
