import geopandas as gpd, os, numpy as np, pandas as pd
base=os.environ['AGENT_DATA_DIR']
a=gpd.read_file(os.path.join(base,'pm25_candidate_a.gpkg')); b=gpd.read_file(os.path.join(base,'pm25_candidate_b.gpkg')); m=gpd.read_file(os.path.join(base,'pm25_2024_eligible_monitors.gpkg'))
print('A equals B IDs/order?',a.location_id.equals(b.location_id),'geom equal?',a.geometry.equals(b.geometry))
print('duplicate IDs/geoms',a.location_id.duplicated().sum(), b.location_id.duplicated().sum(),a.geometry.duplicated().sum())
d=a[['location_id','predicted_ug_m3']].merge(b[['location_id','predicted_ug_m3']],on='location_id',suffixes=('_a','_b'),validate='one_to_one')
print('by ID',len(d),'missing',d.isna().sum().to_dict(),'pred minmax',d.predicted_ug_m3_a.min(),d.predicted_ug_m3_a.max(),d.predicted_ug_m3_b.min(),d.predicted_ug_m3_b.max())
print('deltas', (d.predicted_ug_m3_b-d.predicted_ug_m3_a).describe(percentiles=[.5,.9,.95,.99]).to_dict())
print('nonzero count',((d.predicted_ug_m3_b-d.predicted_ug_m3_a).abs()>1e-9).sum())
# geometries by matched ID
ax=a.set_index('location_id').geometry; bx=b.set_index('location_id').geometry
print('geometry mismatches by ID', (ax.distance(bx)>0).sum())
d['delta']=d.predicted_ug_m3_b-d.predicted_ug_m3_a; d['absdelta']=d.delta.abs()
print('top deltas')
print(d.sort_values('absdelta',ascending=False).head(20).to_string(index=False))
print('\nmonitor counts/dups/range',len(m),m.site_id.duplicated().sum(),m.pm25_ug_m3.describe().to_dict())
print('monitor ids example',m.site_id.head(15).tolist())