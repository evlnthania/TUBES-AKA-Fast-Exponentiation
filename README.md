# Sales Growth Simulator — Tubes AKA

Aplikasi Python + Streamlit untuk simulasi pertumbuhan penjualan lima kategori produk Amazon dengan skenario pertumbuhan yang bisa diatur (default 5% per bulan), serta pengujian running time tiga algoritma perpangkatan.

## Cara menjalankan di VS Code (Windows)

1. Ekstrak ZIP dan buka folder AKA_Sales_Growth di VS Code.
2. Buka Terminal > New Terminal.
3. Jalankan:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Jika Windows mengenali Python sebagai `py`, ganti `python` dengan `py`. Browser akan membuka aplikasi (biasanya http://localhost:8501). Tekan Ctrl+C di terminal untuk menghentikan server.

## Fitur
1. **Simulasi penjualan:** atur pertumbuhan (%) dan periode bulan, lalu pilih Fast Iterative, Fast Recursive, atau Naive Iterative. Lima kategori dengan baseline terbesar ditampilkan bersama tabel dan grafik.
2. **Pengujian algoritma:** pilih algoritma yang dibandingkan (satu sampai tiga), tentukan input size maksimum, pilih mode ukuran input, lalu Jalankan pengujian.
   - **Standar:** daftar ukuran tetap (1, 10, 20, 50, ... sampai maksimum).
   - **Kasus terbaik & terburuk:** n = 2^k (terbaik: hanya squaring) dan n = 2^k - 1 (terburuk: semua bit bernilai 1), sampai maksimum. Tabel dan grafik diberi kolom/garis putus-putus "Kasus".
   - **Kustom:** daftar n sendiri, dipisah koma (bilangan bulat, 1 sampai maksimum, paling banyak 40 nilai).
   - Hasil berupa tabel dengan kolom Tercepat (selisih di bawah 20% dianggap seri, ditulis dengan tanda ≈), Percepatan Naive/Fast, dan Rasio Rec/Iter, grafik log-log, serta unduhan CSV. Kolom perbandingan hanya muncul jika algoritma terkait dipilih.
3. **Dataset & algoritma:** lima kategori, sumber dataset, kelas kompleksitas, dan kode tiga algoritma.

## Model matematika
P_n = P_0 × (1 + r)^n, dengan r default 5% per bulan. P_0 adalah jumlah boughtInLastMonth per kategori, n periode (bulan), P_n unit proyeksi pada bulan ke-n, bukan jumlah kumulatif. Dataset adalah snapshot; r adalah asumsi skenario, bukan pertumbuhan historis.

## Tiga implementasi

| Algoritma | Time complexity | Space complexity |
|---|---|---|
| Fast Iterative | O(log n) | O(1) |
| Fast Recursive | O(log n) | O(log n) |
| Naive Iterative | O(n) | O(1) |

Basis pengujian x = 1 + pertumbuhan pada tab Simulasi Penjualan (default 1.05). Input size n adalah eksponen, bukan jumlah baris CSV. Benchmark mengukur fungsi pangkat saja, bukan pembacaan data atau plotting. Waktu adalah median lima pengukuran per input dalam mikrodetik per pemanggilan; jumlah pemanggilan batch adaptif. Selisih di bawah sekitar 10-20% tidak dapat dibedakan dari derau pengukuran, dan hasil dapat berbeda sesuai perangkat dan kondisi pengukuran.

## Isi folder
- app.py: antarmuka aplikasi dan alur.
- algorithms.py: algoritma, proyeksi, benchmark, ukuran input (standar, terbaik/terburuk, kustom), dan kolom perbandingan.
- category_sales.csv: agregasi 248 kategori dari seluruh 1.426.337 baris data (aplikasi hanya memakai lima kategori terbesar).
- preprocess.py: skrip reproduksi agregasi data asli.
- requirements.txt: dependensi.
- test_algorithms.py dan test_app.py: pengujian otomatis (fungsi dan antarmuka).
- .streamlit/config.toml: tema.

## Reproduksi data
Opsional: letakkan dua CSV mentah dalam folder proyek lalu jalankan:
```powershell
python preprocess.py --products "amazon_products(1).csv" --categories "amazon_categories(2).csv"
```
Sumber: https://www.kaggle.com/datasets/asaniczka/amazon-products-dataset-2023-1-4m-products

## Tes
```powershell
python -m unittest -v
```
