from pathlib import Path
import os
ws=Path(os.environ['AGENT_WORKSPACE'])
test=r'''"""Small local unit tests for terrain_cover_pipeline."""
import unittest
import numpy as np
import terrain_cover_pipeline as pipeline


class SlopeTests(unittest.TestCase):
    def test_planar_surface_has_expected_slope(self):
        # z rises 2 m per column and 3 m per row at one-metre spacing.
        rows, cols = np.indices((7, 8))
        dem = 2.0 * cols + 3.0 * rows
        slope, valid = pipeline.calculate_slope(dem, 1.0, 1.0)
        expected = np.degrees(np.arctan(np.sqrt(13.0)))
        self.assertTrue(np.all(valid[1:-1, 1:-1]))
        self.assertTrue(np.allclose(slope[1:-1, 1:-1], expected))
        self.assertFalse(valid[0].any())

    def test_invalid_neighbor_invalidates_gradient(self):
        dem = np.arange(49, dtype=float).reshape(7, 7)
        ok = np.ones(dem.shape, dtype=bool)
        ok[3, 3] = False
        slope, valid = pipeline.calculate_slope(dem, 30, 30, ok)
        self.assertFalse(valid[3, 3])
        self.assertFalse(valid[3, 2])
        self.assertTrue(np.isnan(slope[3, 3]))


class SummaryTests(unittest.TestCase):
    def test_developed_and_other_class_aggregation(self):
        codes = np.array([[21, 22, 41], [24, 11, 0]])
        slopes = np.array([[1., 3., 5.], [7., 9., 99.]])
        valid = np.array([[1, 1, 1], [1, 1, 1]], dtype=bool)
        rows = pipeline._summaries(codes, slopes, valid, 900)
        developed, other = rows[:2]
        self.assertEqual(developed["pixel_count"], 3)
        self.assertAlmostEqual(developed["mean_slope_deg"], 11/3)
        self.assertEqual(other["pixel_count"], 2)
        self.assertEqual(other["mean_slope_deg"], 7)
        self.assertEqual(developed["area_km2"], 0.0027)
        self.assertTrue(all(r["landcover_code"] != 0 for r in rows[2:]))


if __name__ == "__main__":
    unittest.main()
'''
(ws/'test_terrain_cover_pipeline.py').write_text(test)
import subprocess,sys
r=subprocess.run([sys.executable,'-m','unittest','-v','test_terrain_cover_pipeline.py'],cwd=ws,capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr)
print((ws/'travis_terrain_cover.csv').read_text()[:1500]); print((ws/'grid_metadata.json').read_text())