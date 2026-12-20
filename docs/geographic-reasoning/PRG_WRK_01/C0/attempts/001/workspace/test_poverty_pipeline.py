"""Unit tests for poverty_pipeline.py (run: python -m unittest -v)."""
import unittest

import geopandas as gpd
import pandas as pd
from shapely.geometry import box

from poverty_pipeline import summarize_acs


class SummarizeTests(unittest.TestCase):
    def setUp(self):
        self.acs = pd.DataFrame({
            "state": [12, 12, 12], "county": [1, 1, 3], "tract": [101, 102, 201],
            "total_population_est": [100, 200, 50],
            "poverty_universe_est": [90, 180, 40],
            "below_poverty_est": [9, 36, 10],
            # Non-additive income values are intentionally not part of summary.
            "median_household_income_usd_est": [10000, 90000, 30000],
        })
        self.boundaries = gpd.GeoDataFrame({
            "GEOID": ["12001", "12003"], "STATEFP": ["12", "12"],
            "NAME": ["Alpha", "Beta"],
        }, geometry=[box(0, 0, 1, 1), box(1, 0, 2, 1)], crs="EPSG:4326")

    def test_sums_counts_rate_and_join(self):
        result = summarize_acs(self.acs, self.boundaries).set_index("GEOID")
        self.assertEqual(len(result), 2)
        self.assertEqual(result.loc["12001", "total_population_est"], 300)
        self.assertEqual(result.loc["12001", "poverty_universe_est"], 270)
        self.assertEqual(result.loc["12001", "below_poverty_est"], 45)
        self.assertEqual(result.loc["12001", "tract_count"], 2)
        self.assertAlmostEqual(result.loc["12001", "poverty_rate_pct"], 100 * 45 / 270, places=4)
        self.assertEqual(result.loc["12001", "county_name"], "Alpha")
        self.assertNotIn("median_household_income_usd_est", result.columns)
        self.assertTrue(result.geometry.notna().all())

    def test_non_florida_rows_excluded(self):
        acs = pd.concat([self.acs, self.acs.iloc[[0]].assign(state=1, county=1)], ignore_index=True)
        result = summarize_acs(acs, self.boundaries)
        self.assertEqual(result.total_population_est.sum(), 350)

    def test_invalid_poverty_relationship_rejected(self):
        bad = self.acs.copy()
        bad.loc[0, "below_poverty_est"] = 99
        with self.assertRaisesRegex(ValueError, "exceeds"):
            summarize_acs(bad, self.boundaries)

    def test_incomplete_boundary_coverage_rejected(self):
        with self.assertRaisesRegex(ValueError, "coverage mismatch"):
            summarize_acs(self.acs.iloc[:-1], self.boundaries)


if __name__ == "__main__":
    unittest.main()
