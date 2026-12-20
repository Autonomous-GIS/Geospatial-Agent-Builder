from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('''    aoi = selected.to_crs(LENGTH_CRS).geometry.union_all()
    roads_m = roads.to_crs(LENGTH_CRS)
    hits = roads_m.geometry.intersects(aoi)
    matched = roads_m.loc[hits].copy()
    clipped = shapely.intersection(matched.geometry.array, aoi)
    lengths_m = pd.Series([geom.length for geom in clipped], index=matched.index, dtype="float64")

    result = matched[ROAD_FIELDS].copy()
''','''    aoi = county_in_roads_crs.geometry.union_all()
    hits = roads.geometry.intersects(aoi)
    matched = roads.loc[hits].copy()
    # Intersect in the source CRS so exact boundary predicates are not changed
    # by projection roundoff; then project the resulting in-county linework
    # solely for metric length measurement.
    clipped_source = shapely.intersection(matched.geometry.array, aoi)
    clipped_metric = gpd.GeoSeries(clipped_source, crs=road_crs).to_crs(LENGTH_CRS)
    lengths_m = pd.Series(clipped_metric.length.to_numpy(), index=matched.index, dtype="float64")

    result = matched[ROAD_FIELDS].copy()
''')
p.write_text(s)
