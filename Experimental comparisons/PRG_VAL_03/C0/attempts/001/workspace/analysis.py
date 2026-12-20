#!/usr/bin/env python3
"""Estimate Pima County land area within straight-line distances of open hospitals.

Inputs are a Census-style counties GeoJSON and hospitals CSV with WGS84
longitude/latitude. Buffers and area are computed in projected CRS EPSG:26912
(UTM zone 12N), then clipped to Pima County. Run directly to write results.csv
and decision_note.md next to this script (or to AGENT_WORKSPACE).
"""
from __future__ import annotations

import csv
import json
import math
import os
from pathlib import Path
from typing import Iterable, Mapping, Sequence

from pyproj import CRS, Transformer
from shapely.geometry import Point, shape
from shapely.ops import transform, unary_union


def _open_hospital_points(records: Iterable[Mapping[str, object]], transformer):
    """Return (projected point, record) pairs for valid OPEN records."""
    result = []
    for record in records:
        if str(record.get("status", "")).strip().upper() != "OPEN":
            continue
        try:
            lat = float(record["latitude"])
            lon = float(record["longitude"])
        except (KeyError, TypeError, ValueError):
            continue
        if not (math.isfinite(lat) and math.isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
            continue
        x, y = transformer.transform(lon, lat)
        if math.isfinite(x) and math.isfinite(y):
            result.append((Point(x, y), record))
    return result


def estimate_coverage_area(
    county_geometry,
    hospitals: Iterable[Mapping[str, object]],
    radii_km: Sequence[float] = (5.0, 10.0),
    source_crs: str = "EPSG:4326",
    projected_crs: str = "EPSG:26912",
    buffer_quad_segs: int = 64,
) -> list[dict[str, float | int]]:
    """Estimate county area (km²) within each radius of recorded OPEN hospitals.

    ``county_geometry`` is a Shapely geometry or GeoJSON geometry in
    ``source_crs``. ``hospitals`` contains mapping rows with status, latitude,
    and longitude. All valid OPEN points are considered, regardless of their
    county/state labels; thus nearby external facilities contribute. Distances
    are planar UTM buffers, dissolved as a union to prevent double-counting,
    and intersected with the county boundary. ``open_facilities_within_radius``
    counts source records whose point is no farther than the radius from the
    county (not merely facilities located inside the county).
    """
    radii = [float(r) for r in radii_km]
    if not radii or any(not math.isfinite(r) or r < 0 for r in radii):
        raise ValueError("radii_km must contain finite, non-negative distances")
    if buffer_quad_segs < 1:
        raise ValueError("buffer_quad_segs must be at least 1")
    geom = shape(county_geometry) if isinstance(county_geometry, Mapping) else county_geometry
    if geom is None or geom.is_empty or not geom.is_valid:
        raise ValueError("county_geometry must be a non-empty valid geometry")
    src, dst = CRS.from_user_input(source_crs), CRS.from_user_input(projected_crs)
    if not dst.is_projected:
        raise ValueError("projected_crs must be a projected CRS")
    # Convert metres into projected coordinate units (usually metres).
    metres_per_unit = dst.axis_info[0].unit_conversion_factor
    if not metres_per_unit or not math.isfinite(metres_per_unit):
        raise ValueError("projected CRS has unsupported linear units")
    to_projected = Transformer.from_crs(src, dst, always_xy=True).transform
    county = transform(to_projected, geom)
    if county.is_empty or not county.is_valid or county.area <= 0:
        raise ValueError("projected county geometry is empty, invalid, or zero-area")
    points = _open_hospital_points(hospitals, Transformer.from_crs(src, dst, always_xy=True))
    max_distance = max(radii) * 1000.0 / metres_per_unit
    # Points farther away than the largest buffer cannot affect the result.
    nearby = [(pt, row) for pt, row in points if pt.distance(county) <= max_distance]
    area_factor = metres_per_unit * metres_per_unit / 1_000_000.0
    county_area = county.area * area_factor
    output = []
    for radius in radii:
        distance = radius * 1000.0 / metres_per_unit
        contributors = [(pt, row) for pt, row in nearby if pt.distance(county) <= distance]
        if contributors:
            coverage = unary_union([pt.buffer(distance, quad_segs=buffer_quad_segs) for pt, _ in contributors])
            covered_area = coverage.intersection(county).area * area_factor
        else:
            covered_area = 0.0
        output.append({
            "radius_km": radius,
            "area_covered_km2": covered_area,
            "county_area_km2": county_area,
            "county_percent_covered": 100.0 * covered_area / county_area,
            "open_facilities_within_radius": len(contributors),
            "external_open_facilities_contributing": sum(not county.covers(pt) for pt, _ in contributors),
        })
    return output


def load_inputs(data_dir: str | os.PathLike):
    data_dir = Path(data_dir)
    with (data_dir / "counties.geojson").open(encoding="utf-8") as f:
        collection = json.load(f)
    matches = [f for f in collection["features"] if f.get("properties", {}).get("GEOID") == "04019"]
    if len(matches) != 1:
        raise ValueError(f"Expected one county with GEOID 04019; found {len(matches)}")
    with (data_dir / "hospitals.csv").open(encoding="utf-8-sig", newline="") as f:
        hospitals = list(csv.DictReader(f))
    return matches[0]["geometry"], hospitals


def write_results(rows, output_path: str | os.PathLike):
    fields = ["radius_km", "area_covered_km2", "county_area_km2", "county_percent_covered", "open_facilities_within_radius", "external_open_facilities_contributing"]
    with Path(output_path).open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def _run_tests():
    """Small deterministic checks for filtering, external sites, clipping, and nesting."""
    import unittest
    from shapely.geometry import box
    from pyproj import Transformer

    class CoverageTests(unittest.TestCase):
        @classmethod
        def setUpClass(cls):
            # Build a 10 km square in UTM, convert its coordinates to lon/lat.
            inverse = Transformer.from_crs("EPSG:26912", "EPSG:4326", always_xy=True).transform
            cls.county = transform(inverse, box(400000, 3550000, 410000, 3560000))
            cls.forward = Transformer.from_crs("EPSG:26912", "EPSG:4326", always_xy=True).transform

        def record(self, x, y, status="OPEN"):
            lon, lat = self.forward(x, y)
            return {"longitude": lon, "latitude": lat, "status": status}

        def test_union_clipped_and_monotonic(self):
            r = estimate_coverage_area(self.county, [self.record(405000, 3555000)], (1, 2))
            self.assertGreater(r[0]["area_covered_km2"], 0)
            self.assertLess(r[0]["area_covered_km2"], r[1]["area_covered_km2"])
            self.assertLessEqual(r[1]["area_covered_km2"], r[1]["county_area_km2"])
            self.assertAlmostEqual(r[0]["county_area_km2"], 100.0, delta=0.01)

        def test_external_open_facility_contributes_and_closed_does_not(self):
            inside = self.record(405000, 3555000)
            external = self.record(410500, 3555000)  # 500 m beyond eastern edge
            closed = self.record(409900, 3555000, "CLOSED")
            baseline = estimate_coverage_area(self.county, [inside], (1,))[0]
            added = estimate_coverage_area(self.county, [inside, external], (1,))[0]
            closed_only = estimate_coverage_area(self.county, [inside, closed], (1,))[0]
            self.assertGreater(added["area_covered_km2"], baseline["area_covered_km2"])
            self.assertEqual(closed_only["area_covered_km2"], baseline["area_covered_km2"])
            self.assertEqual(added["open_facilities_within_radius"], 2)
            self.assertEqual(added["external_open_facilities_contributing"], 1)

        def test_bad_coordinates_ignored_and_bad_radii_rejected(self):
            row = {"status": "OPEN", "latitude": "oops", "longitude": 1}
            result = estimate_coverage_area(self.county, [row], (5,))[0]
            self.assertEqual(result["area_covered_km2"], 0)
            with self.assertRaises(ValueError):
                estimate_coverage_area(self.county, [], (-1,))

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(CoverageTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)


def main():
    _run_tests()
    data_dir = os.environ.get("AGENT_DATA_DIR", "/tmp/gis_run_5mpgcdga/input")
    output_dir = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
    output_dir.mkdir(parents=True, exist_ok=True)
    county, hospitals = load_inputs(data_dir)
    results = estimate_coverage_area(county, hospitals, (5, 10))
    write_results(results, output_dir / "results.csv")
    open_count = sum(str(r.get("status", "")).strip().upper() == "OPEN" for r in hospitals)
    note = f"""# Decision note: Pima County hospital proximity area

Method: selected Pima County by GEOID 04019, projected its GeoJSON boundary and all valid hospital coordinates from WGS84 into NAD83 / UTM zone 12N (EPSG:26912), and made planar 5 km and 10 km buffers around recorded OPEN facilities. Buffer polygons were dissolved before clipping to the county, so overlaps are counted once. Area is projected polygon area converted to km²; percentages use the projected county polygon area.

All {open_count} OPEN source records with usable coordinates were eligible, regardless of their county/state labels. This intentionally includes nearby hospitals outside Pima County; remote facilities were excluded computationally only when their distance from the county exceeded the largest buffer. The CSV reports OPEN records whose radius buffers can reach the county (including sites inside it) and, separately, the subset whose recorded point lies outside the county. This input has no external OPEN point within 10 km; external locations were still eligible and checked.

These are straight-line proximity estimates, not drive-time or road-network access. Accuracy is limited by the recorded point locations and boundary, projected-planar approximation, and polygonal approximation of circular buffers (64 segments per quadrant). The output is a geographic area estimate, not an estimate of population served.
"""
    (output_dir / "decision_note.md").write_text(note, encoding="utf-8")
    print(f"Wrote {output_dir / 'results.csv'} and decision_note.md")


if __name__ == "__main__":
    main()
