#!/usr/bin/env python3
"""Estimate Pima County land area within distance of recorded open hospitals.

Run: python analysis.py [--data-dir DIR] [--output DIR]
Operations are planar in EPSG:32612 (UTM zone 12N); results measure county
footprint covered by the dissolved hospital buffers, avoiding double counting.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

import geopandas as gpd
import pandas as pd
from shapely.geometry import Point, Polygon

ANALYSIS_CRS = "EPSG:32612"  # meters; suitable local projection for Pima County
COUNTY_GEOID = "04019"
DEFAULT_DISTANCES_KM = (5.0, 10.0)


def estimate_area_within_distances(
    county_gdf: gpd.GeoDataFrame,
    hospitals_gdf: gpd.GeoDataFrame,
    distances_km=DEFAULT_DISTANCES_KM,
    analysis_crs: str = ANALYSIS_CRS,
) -> pd.DataFrame:
    """Return unique county area covered by buffers around OPEN hospitals.

    All hospital records are considered, not just those whose county/state
    attribute matches Pima/Arizona. Thus facilities outside the county can
    contribute if their recorded point is close enough. Overlapping buffers
    are dissolved before intersection so area is not double counted.

    Inputs must have known CRSs; hospitals require a ``status`` column and
    point geometries. Distances are in kilometres; output area is km².
    """
    if county_gdf.crs is None or hospitals_gdf.crs is None:
        raise ValueError("Both inputs must have a defined CRS")
    if county_gdf.empty or "geometry" not in county_gdf:
        raise ValueError("County input has no geometry")
    if "status" not in hospitals_gdf:
        raise ValueError("Hospital input must contain a status column")
    distances = tuple(float(d) for d in distances_km)
    if not distances or any(not pd.notna(d) or d <= 0 for d in distances):
        raise ValueError("Distances must be positive numbers in kilometres")

    county = county_gdf.to_crs(analysis_crs).geometry.union_all()
    if county.is_empty or not county.is_valid:
        raise ValueError("County geometry is empty or invalid")
    if county.geom_type not in ("Polygon", "MultiPolygon"):
        raise ValueError(f"Expected polygonal county geometry, got {county.geom_type}")

    hosp = hospitals_gdf.to_crs(analysis_crs)
    hosp = hosp.loc[hosp.status.astype("string").str.strip().str.upper().eq("OPEN")]
    hosp = hosp.loc[hosp.geometry.notna() & ~hosp.geometry.is_empty]
    if not hosp.geometry.geom_type.eq("Point").all():
        raise ValueError("Hospital geometries must all be Points")
    if not hosp.geometry.is_valid.all():
        raise ValueError("Hospital input contains invalid point geometries")

    county_area_km2 = county.area / 1_000_000.0
    output = []
    for distance_km in distances:
        distance_m = distance_km * 1000.0
        # Spatially restrict to points whose buffer can touch the county.
        nearby = hosp.loc[hosp.geometry.distance(county) <= distance_m]
        if nearby.empty:
            covered = county.difference(county)  # empty geometry
        else:
            buffers = nearby.geometry.buffer(distance_m, quad_segs=16)
            coverage = buffers.union_all()
            covered = county.intersection(coverage)
        area = covered.area / 1_000_000.0
        # Guard against numerical noise, not real values.
        area = min(county_area_km2, max(0.0, area))
        output.append({
            "distance_km": distance_km,
            "covered_area_km2": area,
            "county_area_km2": county_area_km2,
            "county_area_covered_pct": 100.0 * area / county_area_km2,
            "open_facilities_within_distance": int(len(nearby)),
        })
    return pd.DataFrame(output)


def load_inputs(data_dir: os.PathLike | str):
    """Load the supplied GeoJSON and CSV as CRS-aware geospatial frames."""
    data_dir = Path(data_dir)
    counties = gpd.read_file(data_dir / "counties.geojson")
    if "GEOID" not in counties.columns:
        raise ValueError("County GeoJSON lacks GEOID")
    selected = counties.loc[counties.GEOID.astype(str).str.zfill(5).eq(COUNTY_GEOID)]
    if len(selected) != 1:
        raise ValueError(f"Expected one county GEOID {COUNTY_GEOID}; found {len(selected)}")

    csv = pd.read_csv(data_dir / "hospitals.csv")
    required = {"latitude", "longitude", "status"}
    if not required.issubset(csv.columns):
        raise ValueError(f"Hospital CSV missing columns: {sorted(required - set(csv.columns))}")
    coords = csv["latitude"].notna() & csv["longitude"].notna()
    valid = csv.loc[coords].copy()
    hospitals = gpd.GeoDataFrame(
        valid,
        geometry=gpd.points_from_xy(valid.longitude, valid.latitude),
        crs="EPSG:4326",
    )
    return selected, hospitals


def run_analysis(data_dir: os.PathLike | str, output_dir: os.PathLike | str) -> pd.DataFrame:
    county, hospitals = load_inputs(data_dir)
    results = estimate_area_within_distances(county, hospitals)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    results.to_csv(output_dir / "results.csv", index=False, float_format="%.6f")
    return results


def _run_tests():
    """Small deterministic tests for external facilities, status, and unioning."""
    import unittest

    class CoverageTests(unittest.TestCase):
        def setUp(self):
            county = gpd.GeoDataFrame(
                {"id": [1]}, geometry=[Polygon([(0, 0), (100, 0), (100, 100), (0, 100)])],
                crs=ANALYSIS_CRS,
            )
            # OPEN points are outside the county but only 4 m from its edge;
            # CLOSED point inside the county must not contribute.
            hospitals = gpd.GeoDataFrame(
                {"status": ["OPEN", "OPEN", "CLOSED"]},
                geometry=[Point(104, 50), Point(104, 50), Point(50, 50)],
                crs=ANALYSIS_CRS,
            )
            self.county, self.hospitals = county, hospitals

        def test_external_open_facility_and_closed_exclusion(self):
            result = estimate_area_within_distances(self.county, self.hospitals, (0.005, 0.010))
            self.assertEqual(result.open_facilities_within_distance.tolist(), [2, 2])
            self.assertGreater(result.covered_area_km2.iloc[0], 0)
            self.assertGreater(result.covered_area_km2.iloc[1], result.covered_area_km2.iloc[0])
            self.assertLess(result.covered_area_km2.iloc[1], result.county_area_km2.iloc[1])

        def test_overlapping_buffer_not_double_counted(self):
            one = self.hospitals.iloc[[0]].copy()
            two = self.hospitals.iloc[[0, 1]].copy()
            a = estimate_area_within_distances(self.county, one, (0.020,))
            b = estimate_area_within_distances(self.county, two, (0.020,))
            # Identical buffers dissolve to the same area, rather than counting
            # the overlapped coverage twice.
            self.assertAlmostEqual(a.covered_area_km2.iloc[0], b.covered_area_km2.iloc[0], places=12)
            self.assertLessEqual(b.covered_area_km2.iloc[0], 0.01)

        def test_no_open_facility_returns_zero(self):
            closed = self.hospitals.loc[self.hospitals.status.eq("CLOSED")]
            result = estimate_area_within_distances(self.county, closed, (1.0,))
            self.assertEqual(result.covered_area_km2.iloc[0], 0.0)
            self.assertEqual(result.open_facilities_within_distance.iloc[0], 0)

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(CoverageTests)
    return unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default=os.environ.get("AGENT_DATA_DIR"),
                        help="directory containing counties.geojson and hospitals.csv")
    parser.add_argument("--output", default=os.environ.get("AGENT_WORKSPACE", "."),
                        help="output directory (default: AGENT_WORKSPACE)")
    parser.add_argument("--test", action="store_true", help="run built-in unit tests, then exit")
    args = parser.parse_args()
    if args.test:
        raise SystemExit(0 if _run_tests() else 1)
    if not args.data_dir:
        parser.error("--data-dir or AGENT_DATA_DIR is required")
    result = run_analysis(args.data_dir, args.output)
    print(result.to_string(index=False))


if __name__ == "__main__":
    main()
