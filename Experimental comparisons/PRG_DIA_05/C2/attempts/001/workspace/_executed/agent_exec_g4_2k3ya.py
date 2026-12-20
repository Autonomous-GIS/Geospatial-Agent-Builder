from pathlib import Path
import os
ws=Path(os.environ['AGENT_WORKSPACE'])
tests='''"""Unit tests for the nearest recorded OPEN hospital implementation."""
import numpy as np
import pandas as pd
import pytest
from pyproj import Geod

from analysis import nearest_open_hospitals


def tracts(*coords):
    return pd.DataFrame({
        "GEOID": [f"040010000{i:02d}" for i in range(len(coords))],
        "NAME": [f"Tract {i}" for i in range(len(coords))],
        "INTPTLAT": [c[0] for c in coords],
        "INTPTLON": [c[1] for c in coords],
    })


def hospitals(rows):
    return pd.DataFrame(rows, columns=["hospital_id", "name", "status", "latitude", "longitude"])


def test_known_one_degree_equatorial_distance_and_coordinate_order():
    out = nearest_open_hospitals(
        tracts((0.0, 0.0)),
        hospitals([("H1", "east", "OPEN", 0.0, 1.0)]),
    )
    assert out.loc[0, "nearest_hospital_id"] == "H1"
    assert out.loc[0, "distance_km"] == pytest.approx(111.319490793, abs=1e-8)


def test_closed_facility_is_excluded_and_open_match_is_nearest():
    hs = hospitals([
        ("C", "closed nearby", " CLOSED ", 0.0, 0.01),
        ("O", "open farther", " open ", 0.0, 0.2),
    ])
    out = nearest_open_hospitals(tracts((0.0, 0.0)), hs)
    assert out.loc[0, "nearest_hospital_id"] == "O"
    assert out.loc[0, "tied_nearest_count"] == 1


def test_equal_distance_tie_is_reported_and_resolved_by_id_not_row_order():
    hs = hospitals([
        ("z", "west", "OPEN", 0.0, -0.1),
        ("a", "east", "OPEN", 0.0, 0.1),
    ])
    out1 = nearest_open_hospitals(tracts((0.0, 0.0)), hs)
    out2 = nearest_open_hospitals(tracts((0.0, 0.0)), hs.iloc[::-1].reset_index(drop=True))
    assert out1.loc[0, "nearest_hospital_id"] == "a"
    assert out1.loc[0, "nearest_hospital_id"] == out2.loc[0, "nearest_hospital_id"]
    assert out1.loc[0, "tied_nearest_count"] == 2
    assert out1.loc[0, "distance_km"] == pytest.approx(out1.loc[0, "second_distance_km"])


def test_runner_up_is_reported_and_each_origin_gets_one_row():
    ts = tracts((0.0, 0.0), (0.0, 2.0))
    hs = hospitals([
        ("1", "one", "OPEN", 0.0, 0.1),
        ("2", "two", "OPEN", 0.0, 2.1),
    ])
    out = nearest_open_hospitals(ts, hs)
    assert len(out) == 2
    assert out.GEOID.tolist() == ts.GEOID.tolist()
    assert out.nearest_hospital_id.tolist() == ["1", "2"]
    assert out.second_hospital_id.notna().all()


def test_no_open_candidates_raises_instead_of_claiming_infinite_distance():
    hs = hospitals([("x", "closed", "CLOSED", 0.0, 0.0)])
    with pytest.raises(ValueError, match="No OPEN"):
        nearest_open_hospitals(tracts((0.0, 0.0)), hs)


def test_invalid_coordinates_and_duplicate_facility_ids_are_rejected():
    with pytest.raises(ValueError, match="bounds"):
        nearest_open_hospitals(
            tracts((91.0, 0.0)), hospitals([("x", "x", "OPEN", 0.0, 0.0)])
        )
    with pytest.raises(ValueError, match="unique"):
        nearest_open_hospitals(
            tracts((0.0, 0.0)), hospitals([
                ("x", "x1", "OPEN", 0.0, 0.0),
                ("x", "x2", "OPEN", 0.0, 1.0),
            ])
        )


def test_result_matches_independent_pyproj_inverse_on_known_pair():
    ts = tracts((32.0, -110.0))
    hs = hospitals([("AZ1", "facility", "OPEN", 32.01, -110.02)])
    out = nearest_open_hospitals(ts, hs)
    _, _, direct_m = Geod(ellps="WGS84").inv(-110.0, 32.0, -110.02, 32.01)
    assert out.loc[0, "distance_km"] == pytest.approx(direct_m / 1000.0, abs=1e-10)
'''
(ws/'test_analysis.py').write_text(tests)
