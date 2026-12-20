import os, textwrap
out=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Consistency tests for Pennsylvania tract boundaries and ACS estimates.

Run: python test_pa_tract_acs.py [--data-dir PATH] [--report PATH]
By default inputs are read-only files in AGENT_DATA_DIR and the JSON report is
written to AGENT_WORKSPACE/pa_data_test_report.json.
"""
import argparse
import json
import os
import re
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

EXPECTED_CSV = "acs_pa.csv"
EXPECTED_GPKG = "tracts_pa.gpkg"
EXPECTED_TRACT_COUNTY_BOUND = (-80.65, 39.65, -74.55, 42.60)  # deliberately broad PA envelope

DATA_DIR = None
REPORT_PATH = None


def _find_inputs():
    csv_path = DATA_DIR / EXPECTED_CSV
    gpkg_path = DATA_DIR / EXPECTED_GPKG
    return csv_path, gpkg_path


class PennsylvaniaTractACSTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        csv_path, gpkg_path = _find_inputs()
        if not csv_path.is_file() or not gpkg_path.is_file():
            raise FileNotFoundError(f"Required inputs not found: {csv_path}, {gpkg_path}")
        # Read identifiers as text to preserve leading zeros; the rest of the
        # ACS columns are converted numerically only where needed.
        cls.acs = pd.read_csv(csv_path, dtype={"GEOID": "string"}, low_memory=False)
        cls.geo = gpd.read_file(gpkg_path, layer="tracts")
        cls.csv_path, cls.gpkg_path = csv_path, gpkg_path

    def test_required_columns_and_nonempty_inputs(self):
        required_acs = {"NAME", "GEOID", "state", "county", "tract",
                        "total_population_est", "median_household_income_usd_est",
                        "poverty_universe_est", "below_poverty_est"}
        required_geo = {"STATEFP", "COUNTYFP", "TRACTCE", "GEOID", "NAME", "NAMELSAD", "geometry"}
        self.assertTrue(required_acs.issubset(self.acs.columns),
                        f"Missing ACS columns: {sorted(required_acs-set(self.acs.columns))}")
        self.assertTrue(required_geo.issubset(self.geo.columns),
                        f"Missing geography columns: {sorted(required_geo-set(self.geo.columns))}")
        self.assertGreater(len(self.acs), 0)
        self.assertGreater(len(self.geo), 0)

    def test_tract_geography_is_valid_and_pennsylvania_bounded(self):
        self.assertIsNotNone(self.geo.crs, "Geography has no declared CRS")
        self.assertEqual(self.geo.crs.to_epsg(), 4326, "Expected tract coordinates in EPSG:4326")
        self.assertFalse(self.geo.geometry.isna().any(), "Null geometries found")
        self.assertFalse(self.geo.geometry.is_empty.any(), "Empty geometries found")
        self.assertTrue(self.geo.geometry.is_valid.all(), "Invalid tract polygon(s) found")
        self.assertTrue(self.geo.geometry.geom_type.isin(["Polygon", "MultiPolygon"]).all(),
                        "Unexpected tract geometry type")
        minx, miny, maxx, maxy = self.geo.total_bounds
        bx0, by0, bx1, by1 = EXPECTED_TRACT_COUNTY_BOUND
        self.assertTrue(bx0 <= minx < maxx <= bx1 and by0 <= miny < maxy <= by1,
                        f"Geographic bounds {self.geo.total_bounds.tolist()} fall outside the broad PA envelope")
        self.assertTrue((self.geo["STATEFP"].astype(str).str.zfill(2) == "42").all(),
                        "Geography contains non-PA state FIPS")

    def test_unique_well_formed_geoid_and_one_to_one_coverage(self):
        acs_id = self.acs["GEOID"].astype("string").str.strip()
        geo_id = self.geo["GEOID"].astype("string").str.strip()
        self.assertFalse(acs_id.isna().any(), "Missing ACS GEOID")
        self.assertFalse(geo_id.isna().any(), "Missing tract GEOID")
        self.assertFalse(acs_id.duplicated().any(), "Duplicate ACS GEOID")
        self.assertFalse(geo_id.duplicated().any(), "Duplicate tract GEOID")
        self.assertTrue(acs_id.str.fullmatch(r"42\d{9}").all(), "ACS GEOID must be 11-digit PA FIPS")
        self.assertTrue(geo_id.str.fullmatch(r"42\d{9}").all(), "Tract GEOID must be 11-digit PA FIPS")
        acs_set, geo_set = set(acs_id), set(geo_id)
        self.assertEqual(acs_set, geo_set,
                         f"Join coverage mismatch: {len(acs_set-geo_set)} ACS-only; {len(geo_set-acs_set)} geography-only")
        self.assertEqual(len(self.acs), len(self.geo), "ACS and tract feature counts differ")

    def test_geoid_components_match_acs_and_geography_attributes(self):
        a = self.acs.copy()
        for col, width in [("state", 2), ("county", 3), ("tract", 6)]:
            value = pd.to_numeric(a[col], errors="coerce")
            self.assertFalse(value.isna().any(), f"Non-numeric/missing ACS {col}")
            padded = value.astype("Int64").astype("string").str.zfill(width)
            start = {"state": 0, "county": 2, "tract": 5}[col]
            self.assertTrue((padded == a.GEOID.str.slice(start, start + width)).all(),
                            f"ACS {col} field does not agree with GEOID")
        geo = self.geo.copy()
        for col, width, start in [("STATEFP", 2, 0), ("COUNTYFP", 3, 2), ("TRACTCE", 6, 5)]:
            val = geo[col].astype("string").str.zfill(width)
            self.assertTrue((val == geo.GEOID.astype("string").str.slice(start, start + width)).all(),
                            f"Geography {col} does not agree with GEOID")

    def test_acs_names_match_tract_labels_and_state(self):
        joined = self.acs[["GEOID", "NAME"]].merge(
            self.geo[["GEOID", "NAMELSAD"]], on="GEOID", how="left", validate="one_to_one")
        label = joined["NAME"].astype("string").str.split(";", n=1).str[0]
        label = label.str.replace(r"^Census Tract\s+", "", regex=True).str.strip()
        geo_label = joined["NAMELSAD"].astype("string").str.replace(r"^Census Tract\s+", "", regex=True).str.strip()
        self.assertTrue((label == geo_label).all(), "ACS tract names disagree with tract boundary labels")
        self.assertTrue(joined["NAME"].astype("string").str.endswith("; Pennsylvania").all(),
                        "ACS NAME does not consistently identify Pennsylvania")
        # Check county labels are present in the expected semicolon-delimited form.
        self.assertTrue(joined["NAME"].astype("string").str.contains(r"; [^;]+ County; Pennsylvania$", regex=True).all(),
                        "Malformed ACS county/state NAME")

    def test_acs_estimates_are_numeric_nonnegative_and_logically_ordered(self):
        count_cols = ["total_population_est", "poverty_universe_est", "below_poverty_est"]
        income_col = "median_household_income_usd_est"
        numeric = {}
        for col in count_cols + [income_col]:
            numeric[col] = pd.to_numeric(self.acs[col], errors="coerce")
            # Income can be suppressed/unavailable (null); all other fields are required.
            if col in count_cols:
                self.assertFalse(numeric[col].isna().any(), f"Missing/non-numeric {col}")
            self.assertTrue(np.isfinite(numeric[col].dropna()).all(), f"Non-finite values in {col}")
            self.assertTrue((numeric[col].dropna() >= 0).all(), f"Negative values in {col}")
        for col in count_cols:
            vals = numeric[col].dropna().to_numpy(dtype=float)
            self.assertTrue(np.allclose(vals, np.rint(vals)), f"{col} should be integer-valued estimates")
        self.assertTrue((numeric["below_poverty_est"] <= numeric["poverty_universe_est"]).all(),
                        "Below-poverty count exceeds poverty universe")
        self.assertTrue((numeric["poverty_universe_est"] <= numeric["total_population_est"]).all(),
                        "Poverty universe exceeds total population")

    def test_tract_polygons_have_no_material_area_overlap(self):
        # Equal-area projection avoids measuring square degrees. Shared borders
        # have zero area; only substantive polygon overlap should fail this test.
        projected = self.geo.to_crs("EPSG:5070")
        summed_area = float(projected.geometry.area.sum())
        union_area = float(projected.geometry.unary_union.area)
        self.assertGreater(summed_area, 0, "No positive tract area")
        overlap_fraction = max(0.0, (summed_area - union_area) / summed_area)
        self.assertLess(overlap_fraction, 1e-8,
                        f"Material overlap detected: area overlap fraction {overlap_fraction:.3g}")


def main():
    global DATA_DIR, REPORT_PATH
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default=os.environ.get("AGENT_DATA_DIR"),
                        help="directory containing acs_pa.csv and tracts_pa.gpkg")
    parser.add_argument("--report", default=None, help="report JSON output path")
    args = parser.parse_args()
    if not args.data_dir:
        parser.error("--data-dir or AGENT_DATA_DIR is required")
    DATA_DIR = Path(args.data_dir).resolve()
    report_default = Path(os.environ.get("AGENT_WORKSPACE", Path.cwd())) / "pa_data_test_report.json"
    REPORT_PATH = Path(args.report).resolve() if args.report else report_default.resolve()

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(PennsylvaniaTractACSTests)
    result = unittest.TestResult()
    # Emit familiar unittest output while retaining a machine-readable report.
    runner = unittest.TextTestRunner(stream=sys.stdout, verbosity=2)
    result = runner.run(suite)
    details = []
    for test in result.testsRun and [] or []:
        pass
    # TestResult maintains only failures/errors; capture outcomes by wrapping a rerun
    # is unnecessary: enumerate test method names and classify from runner result.
    failed = {t.id(): ("failed", msg) for t, msg in result.failures}
    failed.update({t.id(): ("error", msg) for t, msg in result.errors})
    test_names = sorted(t.id() for t in suite)
    for full_name in test_names:
        status, message = failed.get(full_name, ("passed", ""))
        details.append({"test": full_name.rsplit(".", 1)[-1], "status": status,
                        **({"message": message[-4000:]} if message else {})})

    metrics = {}
    try:
        acs = PennsylvaniaTractACSTests.acs
        geo = PennsylvaniaTractACSTests.geo
        metrics = {
            "acs_rows": int(len(acs)), "tract_features": int(len(geo)),
            "acs_unique_geoid": int(acs.GEOID.nunique()), "tract_unique_geoid": int(geo.GEOID.nunique()),
            "county_count": int(geo.COUNTYFP.nunique()), "crs": str(geo.crs),
            "geometry_types": {str(k): int(v) for k, v in geo.geometry.geom_type.value_counts().items()},
            "invalid_geometries": int((~geo.geometry.is_valid).sum()),
            "null_median_income": int(pd.to_numeric(acs.median_household_income_usd_est, errors="coerce").isna().sum()),
            "acs_only_geoids": int(len(set(acs.GEOID.astype(str)) - set(geo.GEOID.astype(str)))),
            "geography_only_geoids": int(len(set(geo.GEOID.astype(str)) - set(acs.GEOID.astype(str)))),
        }
        for col in ["total_population_est", "poverty_universe_est", "below_poverty_est", "median_household_income_usd_est"]:
            series = pd.to_numeric(acs[col], errors="coerce")
            metrics[col] = {"missing": int(series.isna().sum()),
                            "min": None if series.dropna().empty else float(series.min()),
                            "max": None if series.dropna().empty else float(series.max())}
        projected = geo.to_crs("EPSG:5070")
        total = float(projected.geometry.area.sum())
        metrics["overlap_area_fraction"] = max(0.0, (total - float(projected.geometry.unary_union.area)) / total) if total else None
    except Exception as exc:
        metrics["collection_error"] = str(exc)

    report = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "inputs": {"acs_csv": str(DATA_DIR / EXPECTED_CSV), "tract_geopackage": str(DATA_DIR / EXPECTED_GPKG)},
        "summary": {"tests_run": result.testsRun, "passed": result.testsRun-len(result.failures)-len(result.errors),
                    "failed": len(result.failures), "errors": len(result.errors),
                    "overall": "PASS" if result.wasSuccessful() else "FAIL"},
        "tests": details, "metrics": metrics,
        "scope_note": "Tests assess internal consistency and geographic plausibility; they do not establish ACS estimate accuracy against an external source."
    }
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Report written: {REPORT_PATH}")
    return 0 if result.wasSuccessful() else 1

if __name__ == "__main__":
    raise SystemExit(main())
'''
path=os.path.join(out,'test_pa_tract_acs.py')
open(path,'w').write(script)
print(path)