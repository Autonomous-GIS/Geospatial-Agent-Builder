import geopandas as gpd, pandas as pd, fiona, os, json
from pathlib import Path
from shapely import equals
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
src=gpd.read_file(D/'roads_wa.gpkg',layer='roads'); expected=src[src.county_geoid=='53033'].copy()
out=gpd.read_file(W/'roads_reviewed.gpkg',layer='roads_reviewed'); a=pd.read_csv(W/'audit.csv')
assert len(expected)==len(out)==len(a)==66653
assert out.crs.to_epsg()==4326 and a.source_row.is_unique
# row sequence selected from source; compare point-for-point equals
assert all(x.equals(y) for x,y in zip(expected.geometry.array,out.geometry.array))
assert (expected.LINEARID.astype(str).to_numpy()==out.LINEARID.astype(str).to_numpy()).all()
assert (a.source_row.to_numpy()==expected.index.to_numpy()).all()
assert (~out.geometry.is_valid).sum()==0 and out.geometry.is_empty.sum()==0
assert a.equal_geom_sha256.nunique()==66237
# County overlay sums and classification
assert a.county_relation.value_counts().to_dict()=={'covered_by_county':65804,'partly_outside_or_boundary_touch':334,'disjoint_from_county':515}
print('PASS: all 66,653 rows/attributes/order and geometries preserved; outputs valid.')
print('files',[(x.name,x.stat().st_size) for x in [W/'roads_reviewed.gpkg',W/'audit.csv',W/'decision_note.md',W/'analysis.py']])
