# -*- coding: utf-8 -*-
"""Unit tests for GeoAccuracy computations and matrix calculations."""
import unittest
import os
import tempfile

from error_matrix import (
    error_matrix,
    congalton_table1,
    wundram_table2,
    ref_array,
    comp_array,
    ErrorMatrix,
)


class TestErrorMatrixComputations(unittest.TestCase):

    def test_basic_matrix_generation(self):
        ref = ref_array()
        comp = comp_array()
        em = error_matrix(ref, comp)

        self.assertIsInstance(em, ErrorMatrix)
        # Expected shape is 4x4 for classes 1, 2, 3, 4
        self.assertEqual(em.shape, (4, 4))
        self.assertEqual(em.diagonal().sum(), 15 + 9 + 13 + 20)

    def test_congalton_accuracy(self):
        em = congalton_table1()

        # Overall Accuracy: 73.96%
        overall = em.overall_accuracy
        self.assertAlmostEqual(overall, 73.9631336, places=4)

        # User Accuracies
        users = em.users_accuracies
        self.assertAlmostEqual(users[0], 56.521739, places=4)
        self.assertAlmostEqual(users[1], 81.0, places=4)
        self.assertAlmostEqual(users[2], 73.913043, places=4)

        # Producer Accuracies
        producers = em.producers_accuracies
        self.assertAlmostEqual(producers[0], 86.666667, places=4)
        self.assertAlmostEqual(producers[1], 78.640776, places=4)

    def test_wundram_disagreements(self):
        em = wundram_table2().observed_proportions()

        # Quantity Disagreement: 0.1358
        qty = em.quantity_disagreement
        self.assertAlmostEqual(qty, 0.135849, places=4)

        # Allocation Disagreement: 0.2075
        alloc = em.allocation_disagreement
        self.assertAlmostEqual(alloc, 0.207547, places=4)

    def test_csv_exporter(self):
        em = congalton_table1()
        em.title = "Congalton Test Table"

        # Create temp file
        temp_dir = tempfile.gettempdir()
        temp_path = os.path.join(temp_dir, "geoaccuracy_test_matrix.csv")

        try:
            em.save_csv(temp_path)
            self.assertTrue(os.path.exists(temp_path))

            # Read contents
            with open(temp_path, "r", encoding="utf-8") as f:
                content = f.read()

            self.assertIn("Congalton Test Table", content)
            self.assertIn("Quantity Disagreement", content)
            self.assertIn("Allocation Disagreement", content)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_kappa_and_mcc(self):
        em = congalton_table1()

        # Test Kappa
        kp = em.kappa
        self.assertTrue(0.0 <= kp <= 1.0)
        # Congalton table 1 kappa is around 0.6535
        self.assertAlmostEqual(kp, 0.6535, places=3)

        # Test MCC
        mc = em.mcc
        self.assertTrue(-1.0 <= mc <= 1.0)

        # Test Balanced Accuracy
        ba = em.balanced_accuracy
        self.assertTrue(0.0 <= ba <= 100.0)

        # Test F1-scores
        f1s = em.f1_scores
        self.assertEqual(f1s.shape, (4,))
        self.assertTrue(all(0.0 <= x <= 100.0 for x in f1s))

        # Test Macro F1
        macro = em.macro_f1
        self.assertTrue(0.0 <= macro <= 100.0)

        # Test rating
        self.assertIn(em.rating, ["Excellent", "Good", "Fair", "Poor"])
        self.assertTrue(len(em.interpretation) > 0)
        self.assertTrue(len(em.suggestions) > 0)

    def test_html_exporter(self):
        em = congalton_table1()
        em.title = "HTML Exporter Test Table"

        temp_path = os.path.join(tempfile.gettempdir(), "geoaccuracy_test_report.html")
        try:
            metadata = {"Project": "Testing HTML", "Timestamp": "2026-07-07 12:00:00"}
            em.save_html(temp_path, metadata=metadata)
            self.assertTrue(os.path.exists(temp_path))

            with open(temp_path, "r", encoding="utf-8") as f:
                content = f.read()

            self.assertIn("GeoAccuracy Assessment Report", content)
            self.assertIn("HTML Exporter Test Table", content)
            self.assertIn("Matthews Corr (MCC)", content)
            self.assertIn("Testing HTML", content)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_validation_handling(self):
        import numpy as np
        from error_matrix import validate_comparison

        # Valid input
        arr1 = np.array([1, 2, 3])
        arr2 = np.array([1, 2, 3])
        self.assertTrue(validate_comparison(arr1, arr2))

        # Mismatched shapes
        arr3 = np.array([1, 2])
        with self.assertRaises(ValueError):
            validate_comparison(arr1, arr3)

        # Empty arrays
        arr_empty = np.array([])
        with self.assertRaises(ValueError):
            validate_comparison(arr_empty, arr_empty)

        # Non-ndarray type
        with self.assertRaises(TypeError):
            validate_comparison([1, 2, 3], arr2)


if __name__ == "__main__":
    unittest.main()
