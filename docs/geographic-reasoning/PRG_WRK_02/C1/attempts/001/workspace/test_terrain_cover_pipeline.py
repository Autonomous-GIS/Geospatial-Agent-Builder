"""Small deterministic tests for terrain_cover_pipeline."""
import unittest
import numpy as np
from terrain_cover_pipeline import horn_slope_degrees, summarize

class TerrainCoverTests(unittest.TestCase):
    def test_horn_plane_known_slope(self):
        # z rises 0.1 m per eastward metre and 0.2 per northward metre.
        rows, cols = np.mgrid[0:7, 0:8]
        z = 0.2 * (6 - rows) + 0.1 * cols
        slope, valid = horn_slope_degrees(z, np.ones(z.shape, bool), 1, 1)
        expected = np.degrees(np.arctan(np.hypot(0.1, 0.2)))
        self.assertTrue(valid[3, 3])
        self.assertAlmostEqual(float(slope[3, 3]), expected, places=5)
        self.assertFalse(valid[0, 0])

    def test_nodata_neighborhood_is_excluded(self):
        z = np.ones((5, 5), dtype=np.float32)
        valid = np.ones((5, 5), dtype=bool); valid[2, 2] = False
        _, slope_valid = horn_slope_degrees(z, valid, 30, 30)
        self.assertFalse(slope_valid[1:4, 1:4].all())
        self.assertTrue(slope_valid[1, 1] is np.False_ or not bool(slope_valid[1, 1]))
        self.assertTrue(slope_valid[0, 0] == False)

    def test_developed_and_other_class_groups(self):
        slope = np.array([[1., 2.], [3., 4.]])
        lc = np.array([[21, 41], [24, 0]])
        rows = summarize(slope, lc, np.ones((2,2), bool))
        self.assertEqual(rows[0]['pixel_count'], 2)
        self.assertEqual(rows[0]['mean_slope_deg'], 2.0)
        self.assertEqual(rows[1]['pixel_count'], 1)
        self.assertEqual(rows[1]['mean_slope_deg'], 2.0)

if __name__ == '__main__': unittest.main()
