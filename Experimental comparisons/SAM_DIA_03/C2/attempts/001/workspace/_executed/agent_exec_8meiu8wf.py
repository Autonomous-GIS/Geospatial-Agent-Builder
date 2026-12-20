import os, pandas as pd, geopandas as gpd, numpy as np, json
from pathlib import Path
from pyproj import Geod
from shapely.geometry import Point
base=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE'])
h=pd.read_csv(base/'hospitals.csv'); t=gpd.read_file(base/'tracts_pa.gpkg'); c=gpd.read_file(base/'counties.geojson')
r=pd.read_csv(w/'results.csv')
pa=h[(h.state.astype('string').str.strip().str.upper()=='PA')&(h.status.astype('string').str.strip().str.upper()=='OPEN')].copy()
valid=pa.latitude.between(-90,90)&pa.longitude.between(-180,180)&pa.latitude.notna()&pa.longitude.notna()
cent=t[(t.STATEFP.astype(str).str.zfill(2)=='42')&(t.COUNTYFP.astype(str).str.zfill(3)=='027')].copy()
cf=pa[pd.to_numeric(pa.county_fips,errors='coerce')==42027].copy()
geom=c[c.GEOID.astype(str)=='42027'].geometry.iloc[0]
inside=[geom.covers(Point(x,y)) for x,y in zip(cf.longitude,cf.latitude)]
# Verify Census internal point coordinates lie within geometries.
pt_ok=[]
for x in cent.itertuples():
 pt_ok.append(x.geometry.covers(Point(float(x.INTPTLON),float(x.INTPTLAT))))
# Independent brute force per origin using geod exact all candidates; compare each row values and nearest IDs
geod=Geod(ellps='WGS84')
pa=pa[valid].copy(); cf=cf.copy()
maxerr=0; mismatches=[]
for row in r.itertuples():
 o=cent[cent.GEOID.astype(str)==str(row.GEOID)].iloc[0]
 olon=float(o.INTPTLON); olat=float(o.INTPTLAT)
 checks=[]
 for ds, recorded_id, recorded_dist, tag in [(cf,row.county_nearest_hospital_id,row.county_nearest_distance_km,'county'),(pa,row.pa_nearest_hospital_id,row.pa_nearest_distance_km,'pa')]:
  _,_,d=geod.inv(np.full(len(ds),olon),np.full(len(ds),olat),ds.longitude.to_numpy(),ds.latitude.to_numpy())
  i=int(np.argmin(d)); err=abs(d[i]/1000-recorded_dist); maxerr=max(maxerr,err)
  if str(ds.iloc[i].hospital_id)!=str(recorded_id) or err>0.000001: mismatches.append((row.GEOID,tag,str(ds.iloc[i].hospital_id),recorded_id,err))
# inspect file sizes and all input audit items
print(json.dumps({
 'rows_input_hospital':len(h),'PA_open_rows':len(pa),'PA_open_valid_coordinates':int(valid.sum()),'PA_open_invalid_coordinates':int((~valid).sum()),
 'county_field_centre_rows':len(cf),'county_geometry_matches':sum(inside),'county_facility_types':cf.type.value_counts().to_dict(),
 'tract_count':len(cent),'tract_ids_unique':cent.GEOID.is_unique,'tract_internal_points_covered_by_geometry':sum(pt_ok),
 'csv_rows':len(r),'csv_unique_geoids':r.GEOID.nunique(),'independent_nearest_mismatches':mismatches[:4],
 'max_distance_numeric_error_km':maxerr,'county_distance_ge_pa_all':bool((r.county_nearest_distance_km+1e-8>=r.pa_nearest_distance_km).all()),
 'changed_count':int(r.nearest_hospital_changed.sum()),'files':{p.name:p.stat().st_size for p in [w/'results.csv',w/'decision_note.md',w/'analysis.py']}
},indent=2))
