import math
import unittest
from pathlib import Path
import pandas as pd
from algorithms import (ALGORITHMS, COMPLEXITIES, BENCHMARK_BASE, benchmark, benchmark_sizes, project_sales,
                        best_worst_sizes, parse_sizes, tambah_kolom_perbandingan)

class AlgorithmTest(unittest.TestCase):
    def test_correctness(self):
        for name, f in ALGORITHMS.items():
            for x in (0.0, 0.95, 1.0, 1.05, 1.1, -2.0):
                for n in (0, 1, 2, 3, 5, 8, 20, 100):
                    self.assertTrue(math.isclose(f(x,n), x**n, rel_tol=1e-10), (name,x,n))
    def test_large_n(self):
        for name, f in ALGORITHMS.items():
            n = 10000
            self.assertTrue(math.isclose(f(BENCHMARK_BASE,n), BENCHMARK_BASE**n, rel_tol=1e-10), name)
    def test_projection(self):
        for name in ALGORITHMS:
            self.assertTrue(math.isclose(project_sales(1000,5,3,name),1157.625,rel_tol=1e-10))
            self.assertEqual(project_sales(1000,5,0,name),1000)
    def test_sizes(self):
        self.assertEqual(benchmark_sizes(1), [1])
        self.assertEqual(benchmark_sizes(300)[-1], 300)
        self.assertEqual(benchmark_sizes(10000)[-1], 10000)
    def test_benchmark_columns(self):
        names = ["Fast Iterative", "Naive Iterative"]
        df = pd.DataFrame(benchmark([1, 10], names=names))
        self.assertEqual(list(df.columns), ["n"] + names)
        self.assertTrue((df[names] > 0).all().all())

    def test_complexities_match_algorithms(self):
        self.assertEqual(list(COMPLEXITIES), list(ALGORITHMS))

    def test_best_worst_sizes(self):
        kasus = best_worst_sizes(10000)
        self.assertEqual(kasus[8192], "Terbaik (2^k)")
        self.assertEqual(kasus[8191], "Terburuk (2^k-1)")
        self.assertTrue(all(n <= 10000 for n in kasus))
        self.assertEqual(list(kasus), sorted(kasus))
        self.assertEqual(best_worst_sizes(1), {})

    def test_parse_sizes(self):
        self.assertEqual(parse_sizes("100, 1, 10, 10", 1000), ([1, 10, 100], None))
        self.assertIsNotNone(parse_sizes("5, abc", 1000)[1])
        self.assertIsNotNone(parse_sizes("0, 5", 1000)[1])
        self.assertIsNotNone(parse_sizes("5, 5000", 1000)[1])
        self.assertIsNotNone(parse_sizes("", 1000)[1])
        self.assertIsNotNone(parse_sizes(",".join(map(str, range(1, 60))), 1000)[1])

    def test_comparison_columns_and_ties(self):
        df = pd.DataFrame([
            {"n": 10, "Fast Iterative": 1.0, "Fast Recursive": 1.1, "Naive Iterative": 5.0},
            {"n": 20, "Fast Iterative": 1.0, "Fast Recursive": 2.0, "Naive Iterative": 9.0},
        ])
        out = tambah_kolom_perbandingan(df)
        self.assertEqual(out["Tercepat"].tolist(), ["Fast Iterative ≈ Fast Recursive", "Fast Iterative"])
        self.assertEqual(out["Percepatan Naive/Fast (Iter.)"].tolist(), [5.0, 9.0])
        self.assertAlmostEqual(out["Rasio Rec/Iter (Fast)"].iloc[1], 2.0)
        pd.testing.assert_frame_equal(out[df.columns], df)          # kolom asal tidak berubah
        # hanya satu algoritma -> tanpa kolom perbandingan
        self.assertEqual(list(tambah_kolom_perbandingan(df[["n", "Fast Iterative"]]).columns), ["n", "Fast Iterative"])
    def test_dataset(self):
        df=pd.read_csv(Path(__file__).with_name("category_sales.csv"))
        self.assertEqual(len(df),248)
        self.assertEqual(df.product_count.sum(),1426337)
        self.assertEqual(df.baseline_units.sum(),202514600)
        self.assertTrue(df.category_id.is_unique)

if __name__ == "__main__":
    unittest.main()