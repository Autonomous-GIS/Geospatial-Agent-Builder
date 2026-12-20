from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE'])
test=r'''"""Tests for numerical and geographic behavior of the screening workflow."""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import box
import analysis


def test_geodesic_distance_and_outside_county_facility_is_eligible():
    # One origin near the county boundary: the closer facility is outside the
    # origin's county and must still be considered in the recorded inventory.
    fac = pd.DataFrame({
        "hospital_id": ["inside", "outside"], "name": ["In", "Out"],
        "county": ["Travis", "Neighbor"], "county_fips": [48453, 48021],
        "latitude": [30.0, 30.0], "longitude": [-97.0, -97.01],
        "status": ["OPEN", "OPEN"],
    })
    got = analysis.nearest_open_hospital([-97.009], [30.0], fac)
    assert got.loc[0, "nearest_hospital_id"] == "outside"
    assert got.loc[0, "nearest_hospital_county_fips"] == "48021"
    # WGS84 geodesic west/east distance is about 0.965 km at latitude 30.
    assert 0.95 < got.loc[0, "nearest_hospital_distance_km"] < 0.98


def test_only_open_with_valid_coordinates_are_eligible():
    raw = pd.DataFrame({
        "hospital_id": ["open", "closed", "bad"], "name": ["a", "b", "c"],
        "county": ["x"] * 3, "county_fips": [1, 1, 1],
        "latitude": [30, 30, 999], "longitude": [-97, -97, -97],
        "status": [" OPEN ", "CLOSED", "OPEN"],
    })
    assert analysis.prepare_facilities(raw).hospital_id.tolist() == ["open"]


def test_full_travis_results_are_reproducible_and_arithmetic_valid(tmp_path):
    data_dir = Path(os.environ["AGENT_DATA_DIR"])
    result, summary = analysis.run(data_dir, tmp_path)
    assert len(result) == 290
    assert result.GEOID.is_unique and result.GEOID.str.startswith("48453").all()
    assert result.poverty_rate.notna().all()
    np.testing.assert_allclose(result.poverty_rate,
                               result.below_poverty_est / result.poverty_universe_est)
    assert (result.below_poverty_est <= result.poverty_universe_est).all()
    assert (result.nearest_hospital_distance_km >= 0).all()
    assert (result.high_poverty == (result.poverty_rate >= summary["poverty_rate_p75"])).all()
    assert (result.limited_proximity == (result.nearest_hospital_distance_km >= summary["nearest_distance_km_p75"])).all()
    assert (result.priority_both == (result.high_poverty & result.limited_proximity)).all()
    assert summary["facility_count_open_valid"] == 1604
    assert summary["priority_tract_count"] == 10
    assert summary["priority_total_population_est"] == 51633
    assert summary["county_total_population_est"] == 1330015
    assert summary["priority_below_poverty_est"] == 10743
    assert (tmp_path / "results.csv").is_file()
    reread = pd.read_csv(tmp_path / "results.csv", dtype={"GEOID": str})
    assert len(reread) == len(result)
    assert reread.GEOID.is_unique


def test_geoid_mismatch_fails_loudly():
    # A malformed geography/ACS pair must not silently lose a tract.
    tracts = gpd.GeoDataFrame({"GEOID": ["48453000001"]}, geometry=[box(-97.8, 30.1, -97.7, 30.2)], crs="EPSG:4326")
    acs = pd.DataFrame({"GEOID": ["48453000002"], "NAME": ["wrong"],
                        "total_population_est": [10], "poverty_universe_est": [10],
                        "below_poverty_est": [2], "state": [48], "county": [453]})
    hospitals = pd.DataFrame({"hospital_id": ["h"], "name": ["H"], "county": ["Travis"],
                              "county_fips": [48453], "latitude": [30.15], "longitude": [-97.75], "status": ["OPEN"]})
    try:
        analysis.build_results(tracts, acs, hospitals)
    except ValueError as e:
        assert "mismatch" in str(e)
    else:
        raise AssertionError("GEOID mismatch should fail")
'''
(w/'test_analysis.py').write_text(test)
print(w/'test_analysis.py')