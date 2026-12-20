import os,pathlib,json,geopandas as gpd,pandas as pd,numpy as np
from shapely.geometry import Point
from shapely.ops import transform
from pyproj import Transformer
from matplotlib import pyplot as plt
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
tract=gpd.read_file(root/'tracts_az.gpkg',layer='tracts')
tract['STATEFP']=tract.STATEFP.astype(str).str.zfill(2); tract['COUNTYFP']=tract.COUNTYFP.astype(str).str.zfill(3)
tract=tract[(tract.STATEFP=='04')&(tract.COUNTYFP=='013')].copy()
out=pd.read_csv(ws/'tract_location_check.csv',dtype={'GEOID':str})
source_ids=tract.GEOID.astype(str).tolist(); outids=out.GEOID.tolist()
h=pd.read_csv(root/'hospitals.csv',dtype={'hospital_id':'string'})
h=h[(h.state.astype(str).str.strip().str.upper()=='AZ')&(h.status.astype(str).str.strip().str.upper()=='OPEN')].copy()
h=h[h.latitude.between(-90,90)&h.longitude.between(-180,180)]
hg=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs=4326).to_crs(26912)
tr=tract.to_crs(26912).set_index(tract.GEOID.astype(str))
# Independent exhaustive Shapely min-distance validation of all outputs against all AZ OPEN points.
ids=out.GEOID.tolist(); errors=[]
for rec in out.itertuples(index=False):
 for prefix in ('centroid','representative'):
  point= gpd.GeoSeries([Point(getattr(rec,prefix+'_longitude'),getattr(rec,prefix+'_latitude'))],crs=4326).to_crs(26912).iloc[0]
  ds=np.array([point.distance(g) for g in hg.geometry])
  expected_i=int(np.argmin(ds)); expected=float(ds[expected_i]/1000)
  reported=float(getattr(rec,prefix+'_nearest_distance_km'))
  reported_id=str(getattr(rec,prefix+'_nearest_hospital_id'))
  expected_id=str(hg.iloc[expected_i].hospital_id)
  if abs(expected-reported)>0.00002 or expected_id!=reported_id: errors.append((rec.GEOID,prefix,expected,reported,expected_id,reported_id))
print(json.dumps({'input_tract_rows':len(tract),'output_rows':len(out),'ID_order_matches':source_ids==outids,'AZ_OPEN_valid_hospital_rows':len(hg),'nearest_minimum_disagreements':len(errors),'centroid_within_count':int(out.centroid_within_tract.sum()),'representative_within_count':int(out.representative_within_tract.sum()),'csv_nulls':int(out.isna().sum().sum()),'csv_unique_GEOID':int(out.GEOID.nunique()),'note_words':len((ws/'decision_note.md').read_text().split())},indent=2))
if errors: print(errors[:5])
