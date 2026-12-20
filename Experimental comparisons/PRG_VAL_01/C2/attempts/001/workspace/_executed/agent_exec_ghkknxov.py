import os, pathlib, json
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(parents=True,exist_ok=True)
script=r'''"""Dataset-specific QA for Pennsylvania tract polygons and ACS estimates.

Run from the project environment with:
    pytest -q test_pa_tract_acs.py
Input paths default to AGENT_DATA_DIR; PA_DATA_DIR can be set explicitly.
"""
from __future__ import annotations

import os
from pathlib import Path
import re

import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
from shapely.geometry import Point

DATA_DIR = Path(os.environ.get("PA_DATA_DIR", os.environ.get("AGENT_DATA_DIR", "input")))
ACS_PATH = DATA_DIR / "acs_pa.csv"
TRACTS_PATH = DATA_DIR / "tracts_pa.gpkg"
LAYER = "tracts"


def assert_same_ids(left, right):
    """Require one-to-one GEOID coverage and report bounded mismatch samples."""
    left, right = set(map(str, left)), set(map(str, right))
    missing = sorted(left - right)
    extra = sorted(right - left)
    assert not missing and not extra, (
        f"GEOID coverage differs: ACS-only={missing[:8]}, tract-only={extra[:8]} "
        f"(counts {len(missing)}, {len(extra)})"
    )


def assert_poverty_bounds(population, universe, below):
    """Check count-estimate nonnegativity and nested universe relationships."""
    arrays = [np.asarray(x, dtype=float) for x in (population, universe, below)]
    pop, univ, poor = arrays
    assert all(np.isfinite(x).all() for x in arrays), "count estimates must be finite"
    assert (pop >= 0).all() and (univ >= 0).all() and (poor >= 0).all(), "count estimates must be nonnegative"
    assert (univ <= pop).all(), "poverty universe exceeds total population"
    assert (poor <= univ).all(), "below-poverty count exceeds poverty universe"


@pytest.fixture(scope="session")
def inputs():
    assert ACS_PATH.is_file(), f"ACS input not found: {ACS_PATH}"
    assert TRACTS_PATH.is_file(), f"tract GeoPackage not found: {TRACTS_PATH}"
    acs = pd.read_csv(ACS_PATH, dtype=str, keep_default_na=False)
    tracts = gpd.read_file(TRACTS_PATH, layer=LAYER)
    return acs, tracts


def test_required_schema_and_nonempty(inputs):
    acs, tracts = inputs
    assert len(acs) > 0 and len(tracts) > 0
    assert {"GEOID", "NAME", "state", "county", "tract", "total_population_est",
            "median_household_income_usd_est", "poverty_universe_est", "below_poverty_est"} <= set(acs)
    assert {"GEOID", "STATEFP", "COUNTYFP", "TRACTCE", "NAMELSAD", "INTPTLAT", "INTPTLON"} <= set(tracts)
    assert "geometry" in tracts and tracts.geometry.name == "geometry"


def test_unique_nonblank_identifiers_and_one_to_one_join(inputs):
    acs, tracts = inputs
    for label, values in (("ACS", acs.GEOID), ("tracts", tracts.GEOID)):
        ids = values.astype(str)
        assert ids.str.fullmatch(r"42\d{9}").all(), f"{label}: malformed/non-PA 11-digit GEOID"
        assert ids.is_unique, f"{label}: duplicate GEOIDs"
    assert_same_ids(acs.GEOID, tracts.GEOID)


def test_census_geography_components_agree_across_files(inputs):
    acs, tracts = inputs
    a = acs.set_index("GEOID", drop=False)
    g = tracts.copy()
    g["GEOID"] = g.GEOID.astype(str)
    g = g.set_index("GEOID", drop=False)
    assert (a.state.astype(str) == a.GEOID.str[:2]).all(), "ACS state != GEOID prefix"
    assert (a.county.astype(str) == a.GEOID.str[2:5]).all(), "ACS county != GEOID component"
    assert (a.tract.astype(str) == a.GEOID.str[5:]).all(), "ACS tract != GEOID component"
    for acs_col, geo_col in (("state", "STATEFP"), ("county", "COUNTYFP"), ("tract", "TRACTCE")):
        actual = g.loc[a.index, geo_col].astype(str).str.zfill({"state":2,"county":3,"tract":6}[acs_col])
        expected = a[acs_col].astype(str).str.zfill({"state":2,"county":3,"tract":6}[acs_col])
        assert actual.equals(expected), f"ACS {acs_col} disagrees with tract polygon attributes"


def test_geographic_crs_geometry_and_pennsylvania_extent(inputs):
    _, tracts = inputs
    assert tracts.crs is not None, "tract CRS is missing"
    assert tracts.crs.to_epsg() == 4326, f"expected supplied tract coordinates in EPSG:4326, got {tracts.crs}"
    geom = tracts.geometry
    assert not geom.isna().any(), "null tract geometry"
    assert not geom.is_empty.any(), "empty tract geometry"
    assert geom.is_valid.all(), "invalid tract geometry"
    assert geom.geom_type.eq("MultiPolygon").all(), "unexpected tract geometry type"
    bounds = tracts.total_bounds
    # Broad PA screening envelope, not a boundary/coverage oracle.
    assert -81.0 <= bounds[0] < bounds[2] <= -74.0 and 39.0 <= bounds[1] < bounds[3] <= 43.0, (
        f"tract bounds outside broad Pennsylvania envelope: {bounds.tolist()}"
    )


def test_census_internal_point_controls_fall_in_their_tracts(inputs):
    """Use INTPTLAT/LON embedded per feature as a location control, not merely CRS metadata."""
    _, tracts = inputs
    lat = pd.to_numeric(tracts.INTPTLAT, errors="coerce")
    lon = pd.to_numeric(tracts.INTPTLON, errors="coerce")
    assert lat.notna().all() and lon.notna().all(), "unparseable Census internal-point coordinates"
    points = gpd.GeoSeries([Point(x, y) for x, y in zip(lon, lat)], crs="EPSG:4326").to_crs(tracts.crs)
    covered = np.array([poly.covers(pt) for poly, pt in zip(tracts.geometry, points)])
    assert covered.all(), f"Census internal point outside own polygon: {tracts.loc[~covered, 'GEOID'].head(8).tolist()}"


def test_acs_name_labels_match_tract_geography(inputs):
    acs, tracts = inputs
    a = acs.set_index("GEOID")
    g = tracts.assign(GEOID=tracts.GEOID.astype(str)).set_index("GEOID")
    labels = a.NAME.str.extract(r"^Census Tract ([^;]+); ([^;]+) County; Pennsylvania$")
    assert labels.notna().all().all(), "ACS NAME does not follow expected tract/county/state format"
    polygon_labels = g.loc[a.index, "NAMELSAD"].str.replace(r"^Census Tract ", "", regex=True)
    assert labels.iloc[:, 0].reset_index(drop=True).equals(polygon_labels.reset_index(drop=True)), "ACS tract label differs from polygon NAMELSAD"


def test_acs_estimates_parse_and_obey_basic_count_relationships(inputs):
    acs, _ = inputs
    count_cols = ["total_population_est", "poverty_universe_est", "below_poverty_est"]
    counts = {c: pd.to_numeric(acs[c], errors="coerce") for c in count_cols}
    assert all(v.notna().all() for v in counts.values()), "missing/non-numeric count estimate"
    income = pd.to_numeric(acs.median_household_income_usd_est.replace("", np.nan), errors="coerce")
    assert income.notna().sum() > 0, "income estimate field has no numeric values"
    assert income.isna().sum() == (acs.median_household_income_usd_est == "").sum(), "income contains nonblank unparseable values"
    assert (income.dropna() >= 0).all(), "negative median household income estimate"
    assert_poverty_bounds(counts["total_population_est"], counts["poverty_universe_est"], counts["below_poverty_est"])


def test_validation_helpers_detect_mutated_counterexamples():
    """Mutation checks: a wrong/missing tract ID and impossible poverty count must fail."""
    with pytest.raises(AssertionError, match="GEOID coverage differs"):
        assert_same_ids(["42001000001", "42001000002"], ["42001000001", "42001000003"])
    with pytest.raises(AssertionError, match="below-poverty count exceeds"):
        assert_poverty_bounds([100], [80], [81])
'''
(ws/'test_pa_tract_acs.py').write_text(script)
print(ws/'test_pa_tract_acs.py')