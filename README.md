
# Sales Growth Simulator — Tubes AKA

Aplikasi simulasi pertumbuhan penjualan e-commerce berbasis Python dan Streamlit untuk menganalisis perbandingan efisiensi algoritma Fast Exponentiation Iteratif, Fast Exponentiation Rekursif, dan Naive Iteratif.

## Studi Kasus

Simulasi menggunakan Amazon Products Dataset 2023 yang memuat 1.426.337 data produk dari 248 kategori. Lima kategori dengan jumlah pembelian tercatat tertinggi digunakan sebagai dasar proyeksi penjualan.

Model pertumbuhan penjualan:

$$P_n = P_0(1+r)^n$$

Keterangan:
- Pₙ: proyeksi penjualan pada bulan ke-n.
- P₀: jumlah penjualan awal berdasarkan kolom boughtInLastMonth.
- r: laju pertumbuhan per bulan.
- n: jumlah bulan proyeksi.

Nilai pertumbuhan awal sebesar 5% per bulan merupakan asumsi skenario simulasi, bukan pertumbuhan penjualan historis Amazon.

## Fitur Aplikasi

### 1. Simulasi Penjualan
- Pengaturan persentase pertumbuhan dan periode proyeksi.
- Pemilihan algoritma perpangkatan.
- Grafik dan tabel proyeksi lima kategori produk.

### 2. Pengujian Algoritma
- Pemilihan algoritma yang akan dibandingkan.
- Pengaturan ukuran input maksimum.
- Tiga mode pengujian: Standar, Kasus Terbaik & Terburuk, dan Kustom.
- Tabel dan grafik perbandingan running time.
- Unduhan hasil pengujian dalam format CSV.

### 3. Dataset & Algoritma
- Informasi lima kategori produk.
- Tabel kompleksitas algoritma.
- Source code masing-masing algoritma.

## Kompleksitas Algoritma

| Algoritma | Time Complexity | Space Complexity |
|---|---|---|
| Naive Iterative | O(n) | O(1) |
| Fast Iterative | O(log n) | O(1) |
| Fast Recursive | O(log n) | O(log n) |

## Metode Pengujian

Pengujian menggunakan basis x = 1 + r dengan nilai awal 1,05. Ukuran input n merupakan nilai eksponen.

Ukuran input standar:
1, 10, 20, 50, 100, 200, 500, 800, 1000, 2000, 5000, dan 10000.

Kasus terbaik dan terburuk menggunakan eksponen dengan pola biner satu digit 1 dan seluruh digit 1. Mode kustom memungkinkan pengguna menentukan ukuran input sendiri.

Running time diukur dalam mikrodetik (µs) per pemanggilan fungsi menggunakan median dari lima pengukuran dengan jumlah pemanggilan batch adaptif. Hasil pengujian dapat berbeda tergantung perangkat dan kondisi pengukuran.

## Struktur File

| File | Keterangan |
|---|---|
| app.py | Antarmuka aplikasi Streamlit |
| algorithms.py | Implementasi algoritma dan pengujian running time |
| category_sales.csv | Data pembelian yang telah diagregasi per kategori |
| requirements.txt | Dependensi Python |
| test_algorithms.py | Pengujian otomatis algoritma |
| README.md | Dokumentasi proyek |

## Cara Menjalankan Aplikasi

Buka folder proyek di VS Code, kemudian jalankan perintah berikut pada terminal:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Pengujian Otomatis

```bash
python -m unittest -v
```
## Anggota Kelompok

- Zahra Ari Syafina
- Thania Evelina Munte
- Grasfi Imanuela Cahyaningtyas

S1 Informatika — Telkom University, 2026.
