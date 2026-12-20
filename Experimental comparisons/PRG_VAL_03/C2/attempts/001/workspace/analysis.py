#!/usr/bin/env python3
"""Estimate county land coverage by unions of recorded OPEN-hospital buffers.

Coordinates in hospitals.csv are assumed WGS84 longitude/latitude. This is a
planar proximity calculation, not a travel-time or healthcare-access model.
"""
from __future__ import annotations
import argparse
import math
import os
from pathlib import Path
import unittest
import numpy as np
import pandas as pd
import geopandas as gpd
from pyproj import CRS, Transformer
from shapely.geometry import Polygon


def estimate_area(county: gpd.GeoDataFrame, hospitals: pd.DataFrame,
                  radii_km=(5.0, 10.0), target_crs="EPSG:32612",
                  quad_segs=32) -> pd.DataFrame:
    """Return clipped union-buffer area for each radius (km and sq km).

    `county` must contain exactly one polygonal study unit with a defined CRS.
    Hospital coordinates are read from `latitude`/`longitude` as WGS84. Every
    OPEN record is considered regardless of its county/state label, so external
    facilities can qualify. Invalid/missing OPEN coordinates are excluded.
    A conservative geographic bounding-box prefilter prevents projection of
    remote records into a local UTM CRS; exact inclusion is then tested in the
    projected CRS. Distances are planar, buffers are polygonal approximations.
    """
    radii = tuple(float(r) for r in radii_km)
    if not radii or any(not math.isfinite(r) or r <= 0 for r in radii):
        raise ValueError("radii_km must contain finite positive values")
    max_m = max(radii) * 1000
    if max_m > 100_000:
        raise ValueError("This local geographic prefilter supports radii up to 100 km")
    target = CRS.from_user_input(target_crs)
    if not target.is_projected or not target.axis_info or not all(
        abs(ax.unit_conversion_factor - 1.0) < 1e-12 for ax in target.axis_info[:2]
    ):
        raise ValueError("target_crs must be projected with metre axes")
    if len(county) != 1 or county.crs is None:
        raise ValueError("county must be one feature with a defined CRS")
    if county.geometry.isna().any() or county.geometry.is_empty.any():
        raise ValueError("county geometry must be non-null and non-empty")
    if not county.geometry.is_valid.all():
        raise ValueError("county geometry is invalid; repair explicitly before analysis")
    geom_type = county.geometry.iloc[0].geom_type
    if geom_type not in ("Polygon", "MultiPolygon"):
        raise ValueError("county geometry must be Polygon or MultiPolygon")
    if not {"status", "latitude", "longitude"}.issubset(hospitals.columns):
        raise ValueError("hospitals requires status, latitude and longitude columns")

    county_wgs = county.to_crs("EPSG:4326")
    minx, miny, maxx, maxy = county_wgs.total_bounds
    pad_lat = max_m / 100_000.0
    max_abs_lat = max(abs(miny), abs(maxy)) + pad_lat
    if max_abs_lat >= 89.9:
        raise ValueError("geographic prefilter is not suitable near the poles")
    pad_lon = max_m / (100_000.0 * math.cos(math.radians(max_abs_lat)))
    status_open = hospitals["status"].astype("string").str.strip().str.upper().eq("OPEN").fillna(False)
    opened = hospitals.loc[status_open].copy()
    lat = pd.to_numeric(opened["latitude"], errors="coerce")
    lon = pd.to_numeric(opened["longitude"], errors="coerce")
    valid = (lat.notna() & lon.notna() & np.isfinite(lat) & np.isfinite(lon)
             & lat.between(-90, 90) & lon.between(-180, 180))
    opened = opened.loc[valid].copy()
    opened["latitude"] = lat.loc[valid].astype(float)
    opened["longitude"] = lon.loc[valid].astype(float)
    usable_count = len(opened)
    bbox = (opened.longitude.between(minx - pad_lon, maxx + pad_lon)
            & opened.latitude.between(miny - pad_lat, maxy + pad_lat))
    nearby = opened.loc[bbox].copy()

    county_m = county.to_crs(target)
    study_geom = county_m.geometry.iloc[0]
    if nearby.empty:
        points = gpd.GeoSeries([], crs="EPSG:4326").to_crs(target)
        distances = np.array([], dtype=float)
    else:
        points = gpd.GeoSeries(gpd.points_from_xy(nearby.longitude, nearby.latitude),
                               index=nearby.index, crs="EPSG:4326").to_crs(target)
        distances = points.distance(study_geom).to_numpy()
    rows = []
    county_area = study_geom.area / 1_000_000
    for radius in radii:
        radius_m = radius * 1000
        selected = np.flatnonzero(distances <= radius_m + 1e-8)
        if len(selected):
            union = points.iloc[selected].buffer(radius_m, quad_segs=quad_segs).union_all()
            covered = union.intersection(study_geom)
        else:
            covered = Polygon()
        if not covered.is_valid:
            raise RuntimeError(f"invalid coverage result for {radius:g} km")
        area = covered.area / 1_000_000
        if area < -1e-9 or area > county_area + 1e-7:
            raise RuntimeError("coverage area violates county bounds")
        rows.append({
            "radius_km": radius,
            "covered_area_km2": area,
            "county_area_km2": county_area,
            "county_covered_pct": 100.0 * area / county_area,
            "open_facilities_within_radius": int(len(selected)),
            "open_records_total": int(status_open.sum()),
            "open_records_with_valid_coordinates": int(usable_count),
            "analysis_crs": target.to_string(),
            "buffer_quad_segs": int(quad_segs),
        })
    return pd.DataFrame(rows)


class EstimateAreaTests(unittest.TestCase):
    """Hand-checkable geometry and eligibility tests."""
    @classmethod
    def setUpClass(cls):
        cls.crs = "EPSG:32612"
        cls.x, cls.y = 500_000.0, 3_500_000.0
        cls.to_wgs = Transformer.from_crs(cls.crs, "EPSG:4326", always_xy=True)

    @classmethod
    def lonlat(cls, x, y):
        return cls.to_wgs.transform(x, y)

    def county(self):
        return gpd.GeoDataFrame({"id": [1]}, geometry=[Polygon([
            (self.x, self.y), (self.x + 100, self.y),
            (self.x + 100, self.y + 100), (self.x, self.y + 100),
            (self.x, self.y)])], crs=self.crs)

    def records(self, entries):
        data=[]
        for x, y, status in entries:
            lon, lat = self.lonlat(x, y)
            data.append({"longitude": lon, "latitude": lat, "status": status})
        return pd.DataFrame(data)

    def test_known_enclosed_disk_area(self):
        r=10.0
        out=estimate_area(self.county(), self.records([(self.x+50, self.y+50, "OPEN")]),
                          radii_km=(r/1000,), target_crs=self.crs)
        q=32
        expected=2*q*r*r*math.sin(math.pi/(2*q))/1_000_000
        self.assertAlmostEqual(out.covered_area_km2.iloc[0], expected, places=12)
        self.assertEqual(out.open_facilities_within_radius.iloc[0], 1)

    def test_external_open_counts_but_closed_and_far_do_not(self):
        r=10.0
        hospitals=self.records([
            (self.x+105, self.y+50, " open "), # 5 m beyond county edge
            (self.x+50, self.y+50, "CLOSED"),
            (self.x+120, self.y+50, "OPEN"), # 20 m from edge
        ])
        out=estimate_area(self.county(), hospitals, radii_km=(r/1000,), target_crs=self.crs)
        area=out.covered_area_km2.iloc[0]
        self.assertGreater(area, 0)
        self.assertLess(area, math.pi*r*r/1_000_000)
        self.assertEqual(out.open_facilities_within_radius.iloc[0], 1)
        self.assertEqual(out.open_records_total.iloc[0], 2)

    def test_increasing_radius_is_monotone(self):
        h=self.records([(self.x+50, self.y+50, "OPEN")])
        out=estimate_area(self.county(), h, radii_km=(.005, .01), target_crs=self.crs)
        self.assertLessEqual(out.covered_area_km2.iloc[0], out.covered_area_km2.iloc[1])

    def test_invalid_open_coordinates_are_excluded(self):
        h=pd.DataFrame([{"latitude": 91.0, "longitude": 0.0, "status": "OPEN"},
                        {"latitude": np.nan, "longitude": 0.0, "status": "OPEN"}])
        out=estimate_area(self.county(), h, radii_km=(.01,), target_crs=self.crs)
        self.assertEqual(out.open_records_with_valid_coordinates.iloc[0], 0)
        self.assertEqual(out.open_facilities_within_radius.iloc[0], 0)
        self.assertEqual(out.covered_area_km2.iloc[0], 0.0)


def run_tests():
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(EstimateAreaTests)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, default=Path(os.environ.get("AGENT_DATA_DIR", "input")))
    parser.add_argument("--output-dir", type=Path, default=Path(os.environ.get("AGENT_WORKSPACE", ".")))
    args=parser.parse_args()
    run_tests()
    counties=gpd.read_file(args.data_dir / "counties.geojson")
    counties["GEOID"] = counties["GEOID"].astype(str).str.zfill(5)
    pima=counties.loc[counties.GEOID.eq("04019")].copy()
    if len(pima) != 1:
        raise ValueError(f"expected one Pima County (GEOID 04019), found {len(pima)}")
    hospitals=pd.read_csv(args.data_dir / "hospitals.csv")
    results=estimate_area(pima, hospitals)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    results.to_csv(args.output_dir / "results.csv", index=False, float_format="%.8f")
    print(results.to_string(index=False))
    print(f"Wrote {args.output_dir / 'results.csv'}")


if __name__ == "__main__":
    main()
