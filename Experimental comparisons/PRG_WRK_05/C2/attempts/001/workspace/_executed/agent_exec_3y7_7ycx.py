from pathlib import Path
import os
ws=Path(os.environ['AGENT_WORKSPACE'])
test=r'''import os
from pathlib import Path
import numpy as np
import pandas as pd
from shapely.geometry import Point, Polygon
import pytest
import analysis


def test_poverty_rate_validates_denominator_and_counts():
    rates = analysis.poverty_rate([1, 0, 5, 3, np.nan], [4, 0, 4, 3, 10])
    assert np.isclose(rates[0], 0.25)
    assert rates[1] != rates[1]  # undefined zero denominator
    assert rates[2] != rates[2]  # below-poverty exceeds universe
    assert np.isclose(rates[3], 1.0)
    assert rates[4] != rates[4]


def test_geographic_nearest_includes_cross_boundary_facility_and_duplicate():
    # Origin sits on a tract polygon boundary; closest recorded facility is
    # outside that polygon. Duplicate facility coordinates must not change distance.
    tract = Polygon([(0, 0), (10, 0), (10, 10), (0, 10)])
    origin = Point(0, 5)
    outside = Point(-3, 5)
    farther_inside = Point(8, 5)
    assert tract.boundary.distance(origin) == 0
    indices, distances = analysis.nearest_facility_matches(
        [origin], [outside, farther_inside, Point(-3, 5)])
    assert indices.tolist() == [0]  # deterministic tie to first duplicate
    assert distances.tolist() == [3.0]


def test_no_facility_is_unknown_not_zero_distance():
    assert np.isnan(analysis.nearest_distances([Point(1, 2)], []))[0]


def test_screen_decision_requires_both_conditions_and_data():
    frame = pd.DataFrame({"poverty_rate": [0.20, 0.30, np.nan, 0.30],
                          "nearest_open_hospital_km": [11.0, 4.0, 15.0, np.nan]})
    result = analysis.make_decisions(frame, poverty_cutoff=0.20, proximity_km=10)
    assert result.screen_status.tolist() == ["INCLUDED", "NOT_INCLUDED", "MISSING_DATA", "MISSING_DATA"]
    assert result.high_poverty.tolist() == [True, True, False, True]
    assert result.limited_proximity.tolist() == [True, False, True, False]


def test_actual_travis_run_and_population_reconciliation(tmp_path):
    input_dir = os.environ.get("AGENT_DATA_DIR")
    if not input_dir:
        pytest.skip("AGENT_DATA_DIR not set; integration inputs unavailable")
    result, summary = analysis.run(input_dir, tmp_path / "results.csv")
    assert len(result) == 290
    assert result.GEOID.is_unique
    assert result.screen_status.value_counts().to_dict() == {
        "NOT_INCLUDED": 280, "INCLUDED": 9, "MISSING_DATA": 1}
    assert summary["county_population_est"] == 1_330_015
    assert summary["included_population_est"] == 48_340
    assert summary["included_poverty_universe_est"] == 37_185
    assert summary["included_below_poverty_est"] == 10_903
    row = result.loc[result.GEOID == "48453000601"].iloc[0]
    assert np.isclose(row.poverty_rate, 0.6822307692307692)
    assert np.isclose(row.nearest_open_hospital_km, 12.304337, atol=1e-5)
    assert row.screen_status == "INCLUDED"
    saved = pd.read_csv(tmp_path / "results.csv", dtype={"GEOID": str})
    assert saved.GEOID.is_unique and len(saved) == 290
'''
(ws/'test_analysis.py').write_text(test)
print('written')