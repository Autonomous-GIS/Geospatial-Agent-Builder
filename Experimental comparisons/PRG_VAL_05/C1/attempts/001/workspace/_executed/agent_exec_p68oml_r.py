from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text().replace('''        for row in group.itertuples(index=False):
            geom = row._clip
            if geom is None or geom.is_empty:
                continue
            unique = geom if claimed is None else geom.difference(claimed)
            length = float(unique.length)
            if length > 0:
                out.append((int(rid), str(row.GEOID), length))
                claimed = unique if claimed is None else shapely.union(claimed, unique)
''','''        for _, row in group.iterrows():
            geom = row["_clip"]
            if geom is None or geom.is_empty:
                continue
            unique = geom if claimed is None else geom.difference(claimed)
            length = float(unique.length)
            if length > 0:
                out.append((int(rid), str(row["GEOID"]), length))
                claimed = unique if claimed is None else shapely.union(claimed, unique)
''')
p.write_text(s)
t=Path(os.environ['AGENT_WORKSPACE'])/'test_analysis.py'
t.write_text('''"""Small geometric fixtures for boundary allocation and conservation."""
import geopandas as gpd
from shapely.geometry import LineString, MultiLineString, Polygon
from analysis import _line_county_parts, _regional_length_m


def fixtures():
    counties = gpd.GeoDataFrame(
        {"GEOID": ["53001", "53003"], "NAME": ["West", "East"]},
        geometry=[Polygon([(0,0),(1,0),(1,1),(0,1)]), Polygon([(1,0),(2,0),(2,1),(1,1)])],
        crs="EPSG:5070",
    )
    roads = gpd.GeoDataFrame(
        {"county_geoid": ["53001", "53001", "53002", "53001"],
         "label": ["cross", "border", "multipart", "duplicate"]},
        geometry=[
            LineString([(0.5,0.5),(1.5,0.5)]),
            LineString([(1,0.1),(1,0.9)]),
            MultiLineString([[(0.1,0.1),(0.3,0.1)],[(0.1,0.2),(0.3,0.2)]]),
            LineString([(0.1,0.8),(0.4,0.8)]),
        ], crs="EPSG:5070")
    # Append an identical source record; inventory multiplicity is preserved.
    roads = gpd.GeoDataFrame(__import__('pandas').concat([roads, roads.iloc[[3]]], ignore_index=True), crs=roads.crs)
    roads["_rid"] = range(len(roads))
    return roads, counties


def test_crossing_and_total_conservation():
    roads, counties = fixtures()
    parts = _line_county_parts(roads, counties)
    totals = parts.groupby("GEOID").length_m.sum()
    # Crossing line: 0.5 in each county; border goes to attributed west county.
    assert abs(totals["53001"] - 1.7) < 1e-9
    assert abs(totals["53003"] - 0.5) < 1e-9
    assert abs(parts.length_m.sum() - _regional_length_m(roads, counties)) < 1e-9


def test_multipart_and_duplicate_features_are_counted():
    roads, counties = fixtures()
    parts = _line_county_parts(roads, counties)
    # Multipart is 0.4 total and the identical 0.3 line is retained twice.
    assert abs(parts.length_m.sum() - (1.0 + 0.8 + 0.4 + 0.3 + 0.3)) < 1e-9
    assert len(parts[parts._rid.isin([3,4])]) == 2
''')
print('wrote tests')