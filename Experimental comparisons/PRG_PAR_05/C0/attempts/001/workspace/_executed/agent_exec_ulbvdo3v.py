import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'test_analysis.py')
t=r'''"""Small synthetic regression tests for developed-share sampling."""
import numpy as np
import geopandas as gpd
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import box
from analysis import estimate_developed_share


def _inputs(tmp_path):
    raster = tmp_path / "tiny.tif"
    # 1 m pixels: developed, other, developed, nodata (top-to-bottom rows).
    with rasterio.open(
        raster, "w", driver="GTiff", width=2, height=2, count=1,
        dtype="uint8", crs="EPSG:3857", transform=from_origin(0, 2, 1, 1),
        nodata=0,
    ) as dst:
        dst.write(np.array([[21, 41], [24, 0]], dtype="uint8"), 1)
    return raster


def test_inclusion_modes_and_nodata(tmp_path):
    raster = _inputs(tmp_path)
    # Full grid and a thin, irregular sliver crossing four cells but no centers.
    tracts = gpd.GeoDataFrame(
        {"GEOID": ["full", "sliver"], "STATEFP": ["53", "53"],
         "COUNTYFP": ["033", "033"], "NAME": ["full", "sliver"]},
        geometry=[box(0, 0, 2, 2), box(0.9, 0.1, 1.1, 1.9)], crs="EPSG:3857",
    )
    path = tmp_path / "tracts.gpkg"
    tracts.to_file(path, driver="GPKG")
    result = estimate_developed_share(path, raster).set_index("GEOID")

    # NoData is excluded: 2 developed among 3 valid cells, either inclusion rule.
    assert result.loc["full", "center_valid_cells"] == 3
    assert result.loc["full", "center_developed_cells"] == 2
    assert result.loc["full", "center_share"] == 2 / 3
    assert result.loc["full", "all_touched_valid_cells"] == 3
    assert result.loc["full", "all_touched_share"] == 2 / 3
    # Center sampling can omit a very small tract; all-touched captures slivers.
    assert result.loc["sliver", "center_valid_cells"] == 0
    assert np.isnan(result.loc["sliver", "center_share"])
    assert result.loc["sliver", "all_touched_valid_cells"] == 3
    assert result.loc["sliver", "all_touched_developed_cells"] == 2
    assert result.loc["sliver", "all_touched_share"] == 2 / 3


def test_county_filter_and_share_bounds(tmp_path):
    raster = _inputs(tmp_path)
    tracts = gpd.GeoDataFrame(
        {"GEOID": ["king", "other"], "STATEFP": ["53", "53"],
         "COUNTYFP": ["033", "061"]},
        geometry=[box(0, 0, 2, 2), box(0, 0, 2, 2)], crs="EPSG:3857",
    )
    path = tmp_path / "tracts.gpkg"
    tracts.to_file(path, driver="GPKG")
    result = estimate_developed_share(path, raster)
    assert result.GEOID.tolist() == ["king"]
    assert result.center_share.between(0, 1).all()
    assert result.all_touched_share.between(0, 1).all()
'''
open(p,'w').write(t)
