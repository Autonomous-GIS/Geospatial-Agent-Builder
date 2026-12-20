"""Focused synthetic checks for categorical zonal inclusion and NoData."""
import numpy as np
import geopandas as gpd
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import box
from analysis import estimate_zonal_share


def test_center_vs_all_touched_and_nodata(tmp_path):
    path = tmp_path / "tiny.tif"
    # 3x3, 10 m cells; 0 is NoData, 21/22 are developed, 41 is not.
    data = np.array([[21, 41, 21], [41, 0, 41], [22, 41, 41]], dtype="uint8")
    with rasterio.open(path, "w", driver="GTiff", height=3, width=3, count=1,
                       dtype="uint8", crs="EPSG:5070", transform=from_origin(0, 30, 10, 10),
                       nodata=0) as dst:
        dst.write(data, 1)
    # Center samples cover five valid cells; the east edge also touches a third column.
    zones = gpd.GeoDataFrame({"id": ["partial"]}, geometry=[box(4, 4, 21, 26)], crs="EPSG:5070")
    out = estimate_zonal_share(path, zones, "id", developed_classes={21, 22})
    row = out.iloc[0]
    assert row.center_valid_cells == 5
    assert row.center_developed_cells == 2
    assert abs(row.center_share - 2 / 5) < 1e-12
    assert row.all_touched_valid_cells > row.center_valid_cells
    assert row.all_touched_developed_cells <= row.all_touched_valid_cells
    assert row.all_touched_valid_cells < 9  # the NoData cell is never in the denominator
    assert 0 <= row.all_touched_share <= 1
    assert row.cell_area_m2 == 100


def test_sliver_has_no_center_samples_but_all_touched_support(tmp_path):
    path = tmp_path / "sliver.tif"
    data = np.full((3, 3), 21, dtype="uint8")
    with rasterio.open(path, "w", driver="GTiff", height=3, width=3, count=1,
                       dtype="uint8", crs="EPSG:5070", transform=from_origin(0, 30, 10, 10),
                       nodata=0) as dst:
        dst.write(data, 1)
    zones = gpd.GeoDataFrame({"id": ["sliver"]}, geometry=[box(9, 5, 11, 25)], crs="EPSG:5070")
    row = estimate_zonal_share(path, zones, "id").iloc[0]
    assert row.center_valid_cells == 0
    assert np.isnan(row.center_share)
    assert row.all_touched_valid_cells > 0
    assert row.all_touched_share == 1.0
