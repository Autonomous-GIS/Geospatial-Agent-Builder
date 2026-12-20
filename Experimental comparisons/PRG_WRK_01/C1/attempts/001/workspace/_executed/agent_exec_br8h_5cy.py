import os, pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
tests=r'''"""Unit tests for the Florida county poverty aggregation pipeline."""
import geopandas as gpd
import pandas as pd
import pytest
from shapely.geometry import box

from poverty_pipeline import aggregate_counties, summarize_with_boundaries


def make_tracts():
    return pd.DataFrame({
        "GEOID": ["12001000100", "12001000200", "12003000100"],
        "total_population_est": [100, 120, 80],
        "poverty_universe_est": [90, 100, 0],
        "below_poverty_est": [18, 20, 0],
    })


def make_boundaries():
    return gpd.GeoDataFrame(
        {"GEOID": ["12001", "12003"], "STATEFP": ["12", "12"],
         "NAME": ["Alachua County", "Baker County"]},
        geometry=[box(0, 0, 1, 1), box(2, 0, 3, 1)], crs="EPSG:4326",
    )


def test_aggregate_sums_counts_and_calculates_weighted_rate():
    out = aggregate_counties(make_tracts()).set_index("GEOID")
    assert out.loc["12001", "tract_count"] == 2
    assert out.loc["12001", "total_population_estimate"] == 220
    assert out.loc["12001", "poverty_universe_estimate"] == 190
    assert out.loc["12001", "below_poverty_estimate"] == 38
    assert out.loc["12001", "above_poverty_estimate"] == 152
    assert out.loc["12001", "poverty_rate_pct"] == pytest.approx(20.0)
    assert out.loc["12003", "poverty_rate_pct"] != out.loc["12003", "poverty_rate_pct"]  # NaN for zero denominator


def test_boundary_join_preserves_counties_and_names():
    out = summarize_with_boundaries(make_tracts(), make_boundaries())
    assert len(out) == 2
    assert out["GEOID"].tolist() == ["12001", "12003"]
    assert out["county_name"].tolist() == ["Alachua County", "Baker County"]
    assert out.crs.to_epsg() == 4326
    assert out.geometry.is_valid.all()


def test_bad_tract_geoid_fails():
    tracts = make_tracts()
    tracts.loc[0, "GEOID"] = "120010100"
    with pytest.raises(ValueError, match="11-digit"):
        aggregate_counties(tracts)


def test_below_poverty_cannot_exceed_universe():
    tracts = make_tracts()
    tracts.loc[0, "below_poverty_est"] = 91
    with pytest.raises(ValueError, match="exceeds"):
        aggregate_counties(tracts)


def test_boundary_coverage_must_match():
    boundaries = make_boundaries().iloc[:1].copy()
    with pytest.raises(ValueError, match="coverage mismatch"):
        summarize_with_boundaries(make_tracts(), boundaries)
'''
(ws/'test_poverty_pipeline.py').write_text(tests)
print('wrote tests')