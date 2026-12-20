"""Focused regression tests for developed-area calculation methods."""
import unittest
import numpy as np
from affine import Affine
from shapely.geometry import box
from compare_developed_area import developed_area_calculations

class DevelopedAreaTests(unittest.TestCase):
    def test_exact_integer_aligned_polygon(self):
        # Four 30 m cells wholly inside the county.
        a = np.full((2, 2), 21, dtype=np.uint8)
        tr = Affine(30, 0, 0, 0, -30, 60)
        r = developed_area_calculations(a, box(0, 0, 60, 60), tr)
        self.assertAlmostEqual(r["center_area_m2"], 3600)
        self.assertAlmostEqual(r["fractional_area_m2"], 3600)

    def test_fractional_boundary_area(self):
        # County covers 45 of each 60 m width: exact developed area is 2700 m².
        a = np.full((2, 2), 22, dtype=np.uint8)
        tr = Affine(30, 0, 0, 0, -30, 60)
        r = developed_area_calculations(a, box(0, 0, 45, 60), tr)
        self.assertAlmostEqual(r["fractional_area_m2"], 2700)
        self.assertNotEqual(r["center_area_m2"], r["fractional_area_m2"])

    def test_classes_and_nodata_mask(self):
        a = np.array([[21, 24], [20, 23]], dtype=np.uint8)
        mask = np.array([[True, False], [True, True]])
        tr = Affine(30, 0, 0, 0, -30, 60)
        r = developed_area_calculations(a, box(0, 0, 60, 60), tr, mask)
        self.assertEqual(r["center_developed_cells"], 2)
        self.assertAlmostEqual(r["fractional_area_m2"], 1800)

    def test_invalid_mask_shape(self):
        with self.assertRaises(ValueError):
            developed_area_calculations(np.ones((2, 2)), box(0, 0, 60, 60),
                                        Affine(30, 0, 0, 0, -30, 60), np.ones((1, 2)))

if __name__ == "__main__":
    unittest.main()
