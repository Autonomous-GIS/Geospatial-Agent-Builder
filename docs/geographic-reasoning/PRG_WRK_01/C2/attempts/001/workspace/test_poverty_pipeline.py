"""Unit/integration-style tests for poverty_pipeline.py; run with pytest."""
import importlib.util
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pytest
from shapely.geometry import Polygon

SCRIPT = Path(__file__).with_name("poverty_pipeline.py")
spec = importlib.util.spec_from_file_location("poverty_pipeline", SCRIPT)
pipeline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pipeline)


def synthetic_inputs(tmp_path):
    # Unequal tract denominators make the pooled ratio visibly unlike a mean rate.
    rows = [
        ["Tract A", 100, 10, 2, "12", "001", "000100", "12001000100"],
        ["Tract B", 900, 90, 45, "12", "001", "000200", "12001000200"],
        ["Tract C", 100, 0, 0, "12", "003", "000100", "12003000100"],
    ]
    cols = ["NAME", "total_population_est", "poverty_universe_est", "below_poverty_est",
            "state", "county", "tract", "GEOID"]
    csv = tmp_path / "tracts.csv"
    pd.DataFrame(rows, columns=cols).to_csv(csv, index=False)
    # Same source schema and a defined CRS; county 3 has a zero poverty denominator.
    polys = [Polygon([(0,0),(1,0),(1,1),(0,1)]), Polygon([(2,0),(3,0),(3,1),(2,1)])]
    boundary = gpd.GeoDataFrame({"GEOID": ["12001", "12003"], "STATEFP": ["12", "12"],
                                 "NAME": ["Alpha", "Gamma"]}, geometry=polys, crs="EPSG:4326")
    geo = tmp_path / "counties.geojson"
    boundary.to_file(geo, driver="GeoJSON")
    return csv, geo


def test_sums_counts_and_uses_pooled_rate(tmp_path):
    csv, geo = synthetic_inputs(tmp_path)
    out = pipeline.build_county_layer(csv, geo).set_index("GEOID")
    row = out.loc["12001"]
    assert row["n_tracts"] == 2
    assert row["poverty_universe_est"] == 100
    assert row["below_poverty_est"] == 47
    assert row["poverty_rate_pct"] == pytest.approx(47.0)
    # 20% and 50% tract rates averaged would be 35%, not 47%.
    assert out.loc["12003", "poverty_rate_pct"] != out.loc["12003", "poverty_rate_pct"]
    assert out.crs.to_epsg() == 4326


def test_run_writes_and_reopens_deliverables(tmp_path):
    csv, geo = synthetic_inputs(tmp_path)
    outdir = tmp_path / "out"
    csv_out, gpkg_out = pipeline.run(csv, geo, outdir)
    assert csv_out.name == "fl_county_poverty.csv" and csv_out.exists()
    assert gpkg_out.name == "fl_county_poverty.gpkg" and gpkg_out.exists()
    table = pd.read_csv(csv_out, dtype={"GEOID": "string"})
    saved = gpd.read_file(gpkg_out, layer="fl_county_poverty")
    assert len(table) == len(saved) == 2
    assert table.GEOID.tolist() == ["12001", "12003"]
    assert saved.GEOID.astype(str).tolist() == ["12001", "12003"]


def test_rejects_mismatched_geoid_components(tmp_path):
    csv, geo = synthetic_inputs(tmp_path)
    data = pd.read_csv(csv, dtype={"state": str, "county": str, "tract": str, "GEOID": str})
    data.loc[0, "GEOID"] = "12999000100"
    data.to_csv(csv, index=False)
    with pytest.raises(ValueError, match="GEOID"):
        pipeline.build_county_layer(csv, geo)


def test_rejects_boundary_coverage_gap(tmp_path):
    csv, geo = synthetic_inputs(tmp_path)
    boundary = gpd.read_file(geo).iloc[:1]
    boundary.to_file(geo, driver="GeoJSON")
    with pytest.raises(ValueError, match="coverage mismatch"):
        pipeline.build_county_layer(csv, geo)
