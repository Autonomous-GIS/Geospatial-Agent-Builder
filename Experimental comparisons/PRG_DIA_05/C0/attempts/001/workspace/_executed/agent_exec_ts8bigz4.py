import os, textwrap
ws=os.environ['AGENT_WORKSPACE']
os.makedirs(ws,exist_ok=True)
analysis='''"""Nearest recorded OPEN Arizona hospitals to Arizona Census tract internal points.

Distances are WGS84 ellipsoidal geodesics (straight-line), not road travel.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import fiona
from pyproj import Geod

_REQUIRED_HOSPITAL = {"hospital_id", "name", "state", "county", "county_fips", "latitude", "longitude", "type", "status"}
_REQUIRED_TRACT = {"GEOID", "INTPTLAT", "INTPTLON"}
_GEOD = Geod(ellps="WGS84")


def load_tracts(gpkg_path: str | Path) -> pd.DataFrame:
    """Read tract attributes from the first GPKG layer; require Census internal points."""
    with fiona.open(gpkg_path) as src:
        frame = pd.DataFrame([dict(feature["properties"]) for feature in src])
    missing = _REQUIRED_TRACT - set(frame.columns)
    if missing:
        raise ValueError(f"tract data missing required fields: {sorted(missing)}")
    return frame


def _validate_coordinates(lat: np.ndarray, lon: np.ndarray, label: str) -> None:
    if not np.isfinite(lat).all() or not np.isfinite(lon).all():
        raise ValueError(f"{label} coordinates must be finite")
    if ((lat < -90) | (lat > 90) | (lon < -180) | (lon > 180)).any():
        raise ValueError(f"{label} coordinates are outside longitude/latitude ranges")


def nearest_open_hospitals(tracts: pd.DataFrame, hospitals: pd.DataFrame) -> pd.DataFrame:
    """Return one row per tract and its nearest OPEN AZ hospital.

    Inputs need the fields used in ``_REQUIRED_*``. GEOID/hospital_id are
    retained as strings. Exact-distance ties resolve by ascending hospital_id.
    """
    missing_t = _REQUIRED_TRACT - set(tracts.columns)
    missing_h = _REQUIRED_HOSPITAL - set(hospitals.columns)
    if missing_t or missing_h:
        raise ValueError(f"missing fields; tracts={sorted(missing_t)}, hospitals={sorted(missing_h)}")
    t = tracts.copy().reset_index(drop=True)
    h = hospitals.copy()
    if t.empty:
        raise ValueError("tract data is empty")
    if t["GEOID"].isna().any() or t["GEOID"].astype(str).duplicated().any():
        raise ValueError("GEOID values must be present and unique")
    # Restrict the nationwide file to the specified geography and status.
    h["state"] = h["state"].astype("string").str.strip().str.upper()
    h["status"] = h["status"].astype("string").str.strip().str.upper()
    h = h.loc[h["state"].eq("AZ") & h["status"].eq("OPEN")].copy()
    if h.empty:
        raise ValueError("no OPEN Arizona hospitals found")
    h["hospital_id"] = h["hospital_id"].astype(str)
    if h["hospital_id"].isna().any() or h["hospital_id"].duplicated().any():
        raise ValueError("Arizona hospital_id values must be present and unique")
    # Sorting makes tie handling reproducible across source row ordering.
    h = h.sort_values("hospital_id", kind="stable").reset_index(drop=True)
    try:
        tlat = pd.to_numeric(t["INTPTLAT"], errors="raise").to_numpy(dtype=float)
        tlon = pd.to_numeric(t["INTPTLON"], errors="raise").to_numpy(dtype=float)
        hlat = pd.to_numeric(h["latitude"], errors="raise").to_numpy(dtype=float)
        hlon = pd.to_numeric(h["longitude"], errors="raise").to_numpy(dtype=float)
    except (TypeError, ValueError) as exc:
        raise ValueError("coordinates must be numeric") from exc
    _validate_coordinates(tlat, tlon, "tract")
    _validate_coordinates(hlat, hlon, "hospital")

    ids, names, counties, fips, types = [], [], [], [], []
    distances = np.empty(len(t), dtype=float)
    for i, (lat, lon) in enumerate(zip(tlat, tlon)):
        # Geod.inv accepts arrays and returns exact ellipsoidal inverse-geodesic distances.
        _, _, metres = _GEOD.inv(np.full(len(h), lon), np.full(len(h), lat), hlon, hlat)
        nearest = int(np.argmin(metres))
        facility = h.iloc[nearest]
        ids.append(facility["hospital_id"])
        names.append(facility["name"])
        counties.append(facility["county"])
        fips.append(facility["county_fips"])
        types.append(facility["type"])
        distances[i] = metres[nearest] / 1000.0

    return pd.DataFrame({
        "GEOID": t["GEOID"].astype(str),
        "tract_name": t["NAMELSAD"] if "NAMELSAD" in t else "",
        "tract_latitude": tlat,
        "tract_longitude": tlon,
        "nearest_hospital_id": ids,
        "nearest_hospital_name": names,
        "nearest_hospital_county": counties,
        "nearest_hospital_county_fips": fips,
        "nearest_hospital_type": types,
        "distance_km": distances,
    })


def analyze(tract_path: str | Path, hospital_path: str | Path) -> pd.DataFrame:
    """Read both source files and return the nearest OPEN AZ hospital per tract."""
    return nearest_open_hospitals(load_tracts(tract_path), pd.read_csv(hospital_path))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tracts", help="Arizona tract GeoPackage")
    parser.add_argument("hospitals", help="hospital CSV")
    parser.add_argument("output", help="output results CSV")
    args = parser.parse_args()
    result = analyze(args.tracts, args.hospitals)
    result.to_csv(args.output, index=False, float_format="%.6f")
    print(f"Wrote {len(result):,} tracts to {args.output}")


if __name__ == "__main__":
    main()
'''
open(ws+'/analysis.py','w').write(analysis)
tests='''"""Tests for the nearest-hospital analysis."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analysis import nearest_open_hospitals, analyze, load_tracts, _GEOD


def tract(geoid="04001000100", lat=32.0, lon=-111.0):
    return pd.DataFrame([{"GEOID": geoid, "INTPTLAT": lat, "INTPTLON": lon,
                         "NAMELSAD": "Census Tract Test"}])


def hospitals():
    return pd.DataFrame([
        {"hospital_id": 2, "name": "Far", "state": "AZ", "county": "A", "county_fips": 1,
         "latitude": 33.0, "longitude": -111.0, "type": "GENERAL", "status": "OPEN"},
        {"hospital_id": 1, "name": "Near", "state": "AZ", "county": "B", "county_fips": 2,
         "latitude": 32.1, "longitude": -111.0, "type": "GENERAL", "status": "OPEN"},
        {"hospital_id": 3, "name": "Closed nearer", "state": "AZ", "county": "A", "county_fips": 1,
         "latitude": 32.001, "longitude": -111.0, "type": "GENERAL", "status": "CLOSED"},
        {"hospital_id": 4, "name": "Out of state", "state": "NM", "county": "C", "county_fips": 3,
         "latitude": 32.0001, "longitude": -111.0, "type": "GENERAL", "status": "OPEN"},
    ])


def test_filters_open_and_arizona_and_uses_geodesic_distance():
    result = nearest_open_hospitals(tract(), hospitals()).iloc[0]
    assert result.nearest_hospital_id == "1"
    _, _, metres = _GEOD.inv(-111.0, 32.0, -111.0, 32.1)
    assert result.distance_km == pytest.approx(metres / 1000, abs=1e-10)


def test_exact_tie_is_deterministic_independent_of_input_order():
    hs = hospitals().iloc[:2].copy()
    hs.loc[hs.hospital_id.eq(2), ["latitude", "longitude"]] = [32.1, -111.0]
    a = nearest_open_hospitals(tract(), hs).iloc[0].nearest_hospital_id
    b = nearest_open_hospitals(tract(), hs.iloc[::-1]).iloc[0].nearest_hospital_id
    assert a == b == "1"


def test_invalid_or_empty_inputs_fail_clearly():
    with pytest.raises(ValueError, match="no OPEN Arizona"):
        nearest_open_hospitals(tract(), hospitals().assign(status="CLOSED"))
    bad = tract(lat=95)
    with pytest.raises(ValueError, match="outside"):
        nearest_open_hospitals(bad, hospitals())


def test_source_integration_and_independent_scalar_nearest_check():
    data = Path(__file__).resolve().parent.parent / "input"
    # Deliverable directory is Workspace; input sits beside it at project root.
    tract_path = data / "tracts_az.gpkg"
    hospital_path = data / "hospitals.csv"
    if not tract_path.exists() or not hospital_path.exists():
        pytest.skip("project source inputs are not present")
    result = analyze(tract_path, hospital_path)
    assert len(result) == len(load_tracts(tract_path)) == 1765
    assert result.GEOID.is_unique and result.distance_km.notna().all()
    assert set(result.nearest_hospital_id).issubset(set(hospitals().hospital_id.astype(str))) is False
    # Independent scalar brute-force Geod.inv check on first source row.
    source_h = pd.read_csv(hospital_path)
    az_open = source_h[(source_h.state == "AZ") & (source_h.status == "OPEN")]
    tr = load_tracts(tract_path).iloc[0]
    lat, lon = float(tr.INTPTLAT), float(tr.INTPTLON)
    pairs = []
    for row in az_open.itertuples():
        _, _, metres = _GEOD.inv(lon, lat, row.longitude, row.latitude)
        pairs.append((metres, str(row.hospital_id)))
    expected_m, expected_id = min(pairs)
    actual = result.iloc[0]
    assert actual.nearest_hospital_id == expected_id
    assert actual.distance_km == pytest.approx(expected_m / 1000, abs=1e-9)
'''
open(ws+'/test_analysis.py','w').write(tests)
print('written',os.listdir(ws))