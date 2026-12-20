"""Tests for the nearest-hospital analysis."""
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
    source_h = pd.read_csv(hospital_path, dtype={"hospital_id": "string"})
    allowed = set(source_h.loc[(source_h.state == "AZ") & (source_h.status == "OPEN"), "hospital_id"].astype(str))
    assert set(result.nearest_hospital_id).issubset(allowed)
    # Independent scalar brute-force Geod.inv check on first source row.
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
