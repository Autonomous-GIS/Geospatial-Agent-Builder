import os, textwrap
w=os.environ['AGENT_WORKSPACE']
code=r'''"""Consistency tests for Pennsylvania tract boundaries and ACS estimates.

Run with: pytest -q test_pa_tract_acs.py
Input paths default to AGENT_DATA_DIR; override with PA_TRACTS_PATH / PA_ACS_PATH.
"""
from __future__ import annotations

import os
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
from pyproj import CRS
from shapely.geometry import Point

DATA_DIR = Path(os.environ.get("AGENT_DATA_DIR", Path(__file__).resolve().parent))
TRACTS_PATH = Path(os.environ.get("PA_TRACTS_PATH", DATA_DIR / "tracts_pa.gpkg"))
ACS_PATH = Path(os.environ.get("PA_ACS_PATH", DATA_DIR / "acs_pa.csv"))


@pytest.fixture(scope="session")
def tracts() -> gpd.GeoDataFrame:
    assert TRACTS_PATH.exists(), f"Tract layer not found: {TRACTS_PATH}"
    return gpd.read_file(TRACTS_PATH)


@pytest.fixture(scope="session")
def acs() -> pd.DataFrame:
    assert ACS_PATH.exists(), f"ACS table not found: {ACS_PATH}"
    # Preserve FIPS components and GEOID as strings so leading zeroes cannot be lost.
    return pd.read_csv(
        ACS_PATH,
        dtype={"GEOID": "string", "state": "string", "county": "string", "tract": "string"},
    )


def test_expected_schema_and_unique_identifiers(tracts, acs):
    required_geo = {"STATEFP", "COUNTYFP", "TRACTCE", "GEOID", "INTPTLAT", "INTPTLON", "geometry"}
    required_acs = {
        "NAME", "total_population_est", "median_household_income_usd_est",
        "poverty_universe_est", "below_poverty_est", "state", "county", "tract", "GEOID",
    }
    assert required_geo.issubset(tracts.columns)
    assert required_acs.issubset(acs.columns)
    assert len(tracts) > 0 and len(acs) > 0
    assert tracts.GEOID.notna().all() and tracts.GEOID.astype(str).is_unique
    assert acs.GEOID.notna().all() and acs.GEOID.is_unique


def test_tract_geometries_have_expected_crs_and_are_usable(tracts):
    assert tracts.crs is not None
    assert CRS.from_user_input(tracts.crs).equals(CRS.from_epsg(4326))
    geom = tracts.geometry
    assert geom.notna().all()
    assert (~geom.is_empty).all()
    assert geom.is_valid.all()
    assert geom.geom_type.isin(["Polygon", "MultiPolygon"]).all()


def test_tracts_are_geographically_in_pennsylvania_and_internal_points_match(tracts):
    """Loose EPSG:4326 PA envelope guards gross mislocation/axis swaps, not borders."""
    minx, miny, maxx, maxy = tracts.total_bounds
    assert -80.7 <= minx <= -80.0
    assert -75.0 <= maxx <= -74.5
    assert 39.5 <= miny <= 40.0
    # The Census water tract in Erie can include lake area north of the land border.
    assert 42.0 <= maxy <= 42.7
    lat = pd.to_numeric(tracts.INTPTLAT, errors="coerce")
    lon = pd.to_numeric(tracts.INTPTLON, errors="coerce")
    assert lat.notna().all() and lon.notna().all()
    assert lat.between(39.5, 42.7).all() and lon.between(-80.7, -74.5).all()
    # Census internal-point metadata should be located in/on its associated tract.
    for geom, x, y in zip(tracts.geometry, lon, lat):
        assert geom.covers(Point(float(x), float(y)))


def test_geometry_geoid_components_are_consistent(tracts):
    state = tracts.STATEFP.astype("string").str.zfill(2)
    county = tracts.COUNTYFP.astype("string").str.zfill(3)
    tract = tracts.TRACTCE.astype("string").str.zfill(6)
    geoid = tracts.GEOID.astype("string").str.zfill(11)
    assert state.eq("42").all(), "STATEFP must be Pennsylvania's FIPS 42"
    assert (state + county + tract).eq(geoid).all()
    assert geoid.str.fullmatch(r"42\d{9}").all()


def test_acs_geoid_components_are_consistent_and_pennsylvania(acs):
    for col, width in (("state", 2), ("county", 3), ("tract", 6), ("GEOID", 11)):
        assert acs[col].notna().all(), f"{col} contains missing identifiers"
        assert acs[col].str.fullmatch(rf"\d{{{width}}}").all(), f"{col} has invalid width/characters"
    assert acs.state.eq("42").all()
    assert (acs.state + acs.county + acs.tract).eq(acs.GEOID).all()
    assert acs.NAME.notna().all()
    assert acs.NAME.str.contains("Census Tract", case=False, regex=False).all()
    assert acs.NAME.str.contains("Pennsylvania", case=False, regex=False).all()


def test_tract_and_acs_geoid_sets_match_one_to_one(tracts, acs):
    boundary_ids = set(tracts.GEOID.astype(str))
    acs_ids = set(acs.GEOID.astype(str))
    assert boundary_ids == acs_ids, (
        f"GEOID mismatch: boundary-only={len(boundary_ids-acs_ids)}, "
        f"ACS-only={len(acs_ids-boundary_ids)}"
    )
    assert len(boundary_ids) == len(tracts) == len(acs)


def test_acs_estimates_are_numeric_finite_and_nonnegative(acs):
    fields = ["total_population_est", "median_household_income_usd_est", "poverty_universe_est", "below_poverty_est"]
    for col in fields:
        values = pd.to_numeric(acs[col], errors="coerce")
        assert values.notna().sum() == acs[col].notna().sum(), f"{col} contains nonnumeric values"
        assert np.isfinite(values.dropna()).all(), f"{col} contains infinity/NaN"
        assert (values.dropna() >= 0).all(), f"{col} contains negative estimates"
    # Income may legitimately be suppressed/missing; nonmissing observations are counts/whole-dollar amounts.
    for col in ("total_population_est", "poverty_universe_est", "below_poverty_est"):
        vals = pd.to_numeric(acs[col]).dropna().to_numpy()
        assert np.allclose(vals, np.round(vals), rtol=0, atol=1e-8), f"{col} should be whole-person estimates"
    assert (acs.below_poverty_est <= acs.poverty_universe_est).all()
    assert (acs.poverty_universe_est <= acs.total_population_est).all()
'''
open(os.path.join(w,'test_pa_tract_acs.py'),'w').write(code)
print('wrote',os.path.join(w,'test_pa_tract_acs.py'))