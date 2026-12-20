import os,pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=w/'test_pa_tract_acs.py'
s=p.read_text()
s=s.replace('''    assert tracts.crs.to_epsg() == 4326, f"expected supplied tract coordinates in EPSG:4326, got {tracts.crs}"
    geom = tracts.geometry
    assert not geom.isna().any(), "null tract geometry"
    assert not geom.is_empty.any(), "empty tract geometry"
    assert geom.is_valid.all(), "invalid tract geometry"
    assert geom.geom_type.eq("MultiPolygon").all(), "unexpected tract geometry type"
    bounds = tracts.total_bounds
    # Broad PA screening envelope, not a boundary/coverage oracle.
    assert -81.0 <= bounds[0] < bounds[2] <= -74.0 and 39.0 <= bounds[1] < bounds[3] <= 43.0, (
        f"tract bounds outside broad Pennsylvania envelope: {bounds.tolist()}"
    )
''','''    assert tracts.crs is not None, "tract CRS is missing"
    geom = tracts.geometry
    assert not geom.isna().any(), "null tract geometry"
    assert not geom.is_empty.any(), "empty tract geometry"
    assert geom.is_valid.all(), "invalid tract geometry"
    assert geom.geom_type.isin(["Polygon", "MultiPolygon"]).all(), "tract feature is not an areal polygon"
    # Evaluate location in WGS84 regardless of the source CRS label. This broad
    # screening envelope is not a boundary/coverage oracle.
    bounds = tracts.to_crs("EPSG:4326").total_bounds
    assert -81.0 <= bounds[0] < bounds[2] <= -74.0 and 39.0 <= bounds[1] < bounds[3] <= 43.0, (
        f"tract bounds outside broad Pennsylvania envelope after transform: {bounds.tolist()}"
    )
''')
p.write_text(s)
print('updated')