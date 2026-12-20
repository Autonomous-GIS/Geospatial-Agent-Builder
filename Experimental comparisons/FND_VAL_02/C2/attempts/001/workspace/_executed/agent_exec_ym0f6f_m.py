import os,pandas as pd,geopandas as gpd,numpy as np,shapely,json
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']);ws=Path(os.environ['AGENT_WORKSPACE'])
r=gpd.read_file(root/'roads_wa.gpkg',layer='roads',columns=['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid'])
k=r[r.county_geoid=='53033'].copy()
dtypes={x:'string' for x in ['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid','mapped_county_geoid','mapped_county_name','strongest_other_county_geoid','strongest_other_county_name','intersected_county_geoids','audit_status','geometry_wkt']}
a=pd.read_csv(ws/'road_boundary_audit.csv',dtype=dtypes)
assert len(a)==len(k)==66653
assert a['source_row_index'].is_unique and a['LINEARID'].is_unique
assert np.array_equal(a['source_row_index'].to_numpy(),k.index.to_numpy())
for col in ['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid']:
    exp=k[col].fillna('').astype(str).to_numpy(); got=a[col].fillna('').astype(str).to_numpy()
    assert np.array_equal(exp,got),f'attribute mismatch {col}'
wg=shapely.from_wkt(a.geometry_wkt.to_numpy())
assert np.all(shapely.equals_exact(wg,k.geometry.to_numpy(),tolerance=0.0)), 'WKT geometry not exact round trip'
assert np.isfinite(a[['road_length_m','recorded_county_intersection_m','recorded_county_length_share','county_union_covered_share']].to_numpy()).all()
assert a.audit_status.value_counts().to_dict()=={'KING_ALIGNED':65844,'OTHER_COUNTY_DOMINANT':524,'PARTIAL_KING_OVERLAP':240,'NO_REFERENCE_OVERLAP':45}
print('validated CSV exact source attribute/geometry roundtrip; rows=',len(a),'size=',(ws/'road_boundary_audit.csv').stat().st_size)
print('status counts',a.audit_status.value_counts().to_dict())