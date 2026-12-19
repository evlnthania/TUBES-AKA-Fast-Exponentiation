"""Tiga implementasi perpangkatan untuk eksponen bilangan bulat n >= 0."""
import math
import re
import statistics
import time


def naive_iterative(x, n):
    result = 1
    for _ in range(n):
        result = result * x
    return result


def fast_iterative(x, n):
    result = 1
    while n > 0:
        if n % 2 == 1:
            result =result * x
        n //= 2
        if n > 0:
            x = x * x
    return result


def fast_recursive(x, n):
    if n == 0:
        return 1
    if n == 1:
        return x
    half = fast_recursive(x, n // 2)
    squared = half * half
    if n % 2 == 0:
        return squared
    return x * squared


ALGORITHMS = {
    "Fast Iterative": fast_iterative,
    "Fast Recursive": fast_recursive,
    "Naive Iterative": naive_iterative,
}
COMPLEXITIES = {
    "Fast Iterative": ("O(log n)", "O(1)"),
    "Fast Recursive": ("O(log n)", "O(log n)"),
    "Naive Iterative": ("O(n)", "O(1)"),
}
BENCHMARK_BASE = 1.05
AMBANG_SERI = 0.20  # selisih waktu < 20% dianggap tak terbedakan (derau pengukuran)


def project_sales(baseline, rate_percent, n, algorithm):
    if n < 0 or int(n) != n:
        raise ValueError("n harus bilangan bulat nonnegatif.")
    if rate_percent <= -100:
        raise ValueError("Pertumbuhan harus lebih besar dari -100%.")
    return baseline * ALGORITHMS[algorithm](1.0 + rate_percent / 100.0, int(n))


def time_algorithm(func, x, n, samples=5, target_seconds=0.004):
    """Median mikrodetik per pemanggilan; input, I/O, & plotting di luar timer."""
    func(x, n)  # warm-up
    repeats = 1
    target_ns = int(target_seconds * 1e9)
    while True:
        start = time.perf_counter_ns()
        for _ in range(repeats):
            func(x, n)
        elapsed = time.perf_counter_ns() - start
        if elapsed >= target_ns or repeats >= 100_000:
            break
        repeats = min(100_000, repeats * 2)
    results = []
    for _ in range(samples):
        start = time.perf_counter_ns()
        for _ in range(repeats):
            func(x, n)
        results.append((time.perf_counter_ns() - start) / repeats / 1000)
    return statistics.median(results)


def benchmark(sizes, x=BENCHMARK_BASE, names=None):
    names = list(ALGORITHMS) if names is None else names
    rows = []
    for n in sizes:
        row = {"n": n}
        expected = x ** n  # hanya validasi, bukan bagian pengukuran
        for name in names:
            func = ALGORITHMS[name]
            result = func(x, n)
            if not math.isclose(result, expected, rel_tol=1e-10):
                raise ValueError(f"Hasil {name} tidak sesuai pada n={n}")
            row[name] = time_algorithm(func, x, n)
        rows.append(row)
    return rows


def benchmark_sizes(max_size):
    candidates = [1, 10, 20, 50, 100, 200, 500, 800, 1000, 2000, 5000, 10000]
    return sorted(set([n for n in candidates if n <= max_size] + [max_size]))


def best_worst_sizes(max_size):
    """Skenario terbaik (n = 2^k) dan terburuk (n = 2^k - 1) perpangkatan cepat, n <= max_size.

    Terbaik: semua bit selain bit teratas bernilai 0 -> hanya squaring.
    Terburuk: semua bit bernilai 1 -> squaring + perkalian pada setiap bit.
    Mengembalikan {n: label} terurut menurut n.
    """
    kasus = {}
    k = 1
    while 2 ** k <= max_size:
        kasus[2 ** k] = "Terbaik (2^k)"
        k += 1
    k = 2
    while 2 ** k - 1 <= max_size:
        kasus[2 ** k - 1] = "Terburuk (2^k-1)"
        k += 1
    return dict(sorted(kasus.items()))


def parse_sizes(text, max_size, max_points=40):
    """Ubah teks 'n1, n2, ...' menjadi daftar n terurut. Mengembalikan (daftar, pesan_error)."""
    potongan = [p for p in re.split(r"[,\s;]+", text.strip()) if p]
    if not potongan:
        return [], "Isi minimal satu nilai n."
    try:
        nilai = sorted({int(p) for p in potongan})
    except ValueError:
        return [], "Daftar n hanya boleh berisi bilangan bulat yang dipisah koma."
    if nilai[0] < 1 or nilai[-1] > int(max_size):
        return [], f"Setiap n harus berada di antara 1 dan {int(max_size):,}."
    if len(nilai) > max_points:
        return [], f"Maksimal {max_points} nilai n."
    return nilai, None


def tambah_kolom_perbandingan(hasil, tol=AMBANG_SERI):
    """Tambah kolom Tercepat dan rasio/percepatan pada tabel running time (tanpa mengubah kolom asal).

    Tercepat memakai aturan seri: algoritma yang waktunya < (1 + tol) kali waktu terkecil
    dianggap tak terbedakan dari yang tercepat, karena derau pengukuran berukuran sebanding.
    """
    hasil = hasil.copy()
    algos = [a for a in ALGORITHMS if a in hasil.columns]

    def tercepat(baris):
        waktu = sorted((baris[a], a) for a in algos)
        terkecil = waktu[0][0]
        seri = [a for t, a in waktu if t / terkecil < 1 + tol]
        return " ≈ ".join(seri)

    if len(algos) >= 2:
        hasil["Tercepat"] = hasil.apply(tercepat, axis=1)
    if {"Naive Iterative", "Fast Iterative"} <= set(algos):
        hasil["Percepatan Naive/Fast (Iter.)"] = hasil["Naive Iterative"] / hasil["Fast Iterative"]
    if {"Fast Iterative", "Fast Recursive"} <= set(algos):
        hasil["Rasio Rec/Iter (Fast)"] = hasil["Fast Recursive"] / hasil["Fast Iterative"]
    return hasil