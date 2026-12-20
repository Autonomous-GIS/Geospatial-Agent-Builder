import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('import pandas as pd\n','import pandas as pd\nfrom pyproj import Geod\n')
s=s.replace('LENGTH_CRS = "EPSG:5070"  # NAD83 / Conus Albers; metres\n','LENGTH_CRS = "EPSG:5070"  # county-overlap QA only\nGEOD = Geod(ellps="WGS84")  # ellipsoidal lengths in metres\n\ndef geodesic_km(geometries):\n    """Sum ellipsoidal lengths of clipped line geometries, ignoring empty parts."""\n    return sum(GEOD.geometry_length(geom) for geom in geometries\n               if geom is not None and not geom.is_empty) / 1000.0\n')
s=s.replace('c = c.to_crs(LENGTH_CRS).reset_index(drop=True)\nr = r.to_crs(LENGTH_CRS).reset_index(drop=True)','c = c.to_crs("EPSG:4326").reset_index(drop=True)\nr = r.to_crs("EPSG:4326").reset_index(drop=True)')
s=s.replace('km = float(clipped.length.sum()) / 1000.0','km = geodesic_km(clipped)')
s=s.replace('union = c.geometry.union_all()\ncounty_overlap_m2 = 0.0','union = c.geometry.union_all()\ncounty_metric = c.to_crs(LENGTH_CRS)\ncounty_overlap_m2 = 0.0')
s=s.replace('sidx = c.sindex\nfor i, geom in enumerate(c.geometry):\n    for j in sidx.intersection(geom.bounds):\n        if j > i:\n            county_overlap_m2 = max(county_overlap_m2, float(geom.intersection(c.geometry.iloc[j]).area))\ncovered_km = float(r.geometry.intersection(union).length.sum()) / 1000.0','sidx = county_metric.sindex\nfor i, geom in enumerate(county_metric.geometry):\n    for j in sidx.intersection(geom.bounds):\n        if j > i:\n            county_overlap_m2 = max(county_overlap_m2, float(geom.intersection(county_metric.geometry.iloc[j]).area))\ncovered_km = geodesic_km(r.geometry.intersection(union))')
s=s.replace('county_sum_km = float(out.road_length_km.sum())','county_sum_km = float(out.road_length_km.sum())')
s=s.replace('GPKG county geometry is in EPSG:5070 to match length CRS.','GPKG county geometry is retained in EPSG:4326; length uses WGS84 ellipsoidal metres.')
p.write_text(s)
print(s[s.index('LENGTH_CRS'):s.index('# County polygons')]); print(s[s.index('# Quality gates'):])