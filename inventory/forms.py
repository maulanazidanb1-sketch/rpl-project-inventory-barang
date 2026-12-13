from django import forms
from .models import Product, StockTransaction


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["name", "sku", "category", "stock", "minimum_stock", "unit"]
        widgets = {"name": forms.TextInput(attrs={"autofocus": True})}


class StockTransactionForm(forms.Form):
    product_name = forms.CharField(
        label="Nama barang",
        max_length=120,
        widget=forms.TextInput(attrs={
            "list": "product-options",
            "placeholder": "Pilih atau ketik nama barang",
            "autocomplete": "off",
        }),
    )
    transaction_type = forms.ChoiceField(
        label="Jenis transaksi", choices=StockTransaction.TYPE_CHOICES
    )
    quantity = forms.IntegerField(label="Jumlah", min_value=1)
    note = forms.CharField(label="Catatan", required=False, max_length=240)

    def clean_product_name(self):
        name = self.cleaned_data["product_name"].strip()
        if not name:
            raise forms.ValidationError("Masukkan nama barang.")
        return name
