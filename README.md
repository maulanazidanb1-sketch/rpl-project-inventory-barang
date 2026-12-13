# StockFlow — Sistem Inventory Barang

StockFlow adalah proyek Django mandiri untuk mengelola persediaan barang. Proyek Mahasiswa di `rpl_project` tetap terpisah dan tidak diperlukan untuk menjalankan aplikasi ini.

## Fitur

- Registrasi, login, dan logout.
- Dashboard stok dan peringatan stok menipis.
- CRUD data barang.
- Transaksi barang masuk/keluar yang memperbarui stok.
- Validasi agar transaksi keluar tidak melebihi stok tersedia.
- Riwayat transaksi.

## Menjalankan di Windows PowerShell

```powershell
cd C:\PraktikumDjango\stockflow_project
& C:\PraktikumDjango\venv\Scripts\python.exe manage.py migrate
& C:\PraktikumDjango\venv\Scripts\python.exe manage.py runserver 8001
```

Buka `http://127.0.0.1:8001/inventory/`. Buat akun di `http://127.0.0.1:8001/accounts/register/`.

## Menjalankan di CMD

```cmd
cd /d C:\PraktikumDjango\stockflow_project
C:\PraktikumDjango\venv\Scripts\python.exe manage.py migrate
C:\PraktikumDjango\venv\Scripts\python.exe manage.py runserver 8001
```

## Pengujian

```powershell
& C:\PraktikumDjango\venv\Scripts\python.exe manage.py check
& C:\PraktikumDjango\venv\Scripts\python.exe manage.py test inventory
```

Database SQLite StockFlow tersimpan di folder proyek ini. Tugas demo: masuk, tambah barang, catat transaksi masuk dan keluar, lalu tunjukkan dashboard dan riwayat.

## Konfigurasi sebelum deploy publik

Untuk lingkungan hosting, atur `DJANGO_SECRET_KEY` ke nilai rahasia baru, `DJANGO_DEBUG=False`, dan `DJANGO_ALLOWED_HOSTS` ke domain situs. Jangan unggah file `.env` atau database lokal.
