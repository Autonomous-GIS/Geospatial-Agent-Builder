import os, pandas as pd, geopandas as gpd, numpy as np, json
from pathlib import Path
from scipy.spatial.distance import cdist
ws=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
r=pd.read_csv(ws/'results.csv'); h=pd.read_csv(data/'hospitals.csv',low_memory=False)
# Independent small candidate verification with direct pairwise distance recomputation for randomly sampled tract centroids
tr=gpd.read_file(data/'tracts_wa.gpkg'); tr['GEOID']=tr.GEOID.astype(str).str.zfill(11); tr=tr[(tr.STATEFP.astype(str).str.zfill(2)=='53')&(tr.COUNTYFP.astype(str).str.zfill(3)=='033')].to_crs('EPSG:32610').set_index('GEOID').loc[r.GEOID]
pts=h[(h.state=='WA')&(h.status=='OPEN')].copy(); p=gpd.GeoDataFrame(pts,geometry=gpd.points_from_xy(pts.longitude,pts.latitude),crs=4326).to_crs(32610)
idx=[0,3,40,100,250,400,494]; calc=[]
for i in idx:
 c=tr.geometry.iloc[i].centroid
 ds=p.geometry.distance(c).to_numpy()
 calc.append(ds.min()/1000)
print('independent sample max abs km delta',max(abs(np.array(calc)-r.nearest_open_wa_distance_km.iloc[idx].to_numpy())))
print('row count',len(r),'unique GEOID',r.GEOID.nunique(),'nulls',int(r.isna().sum().sum()),'ordered metric',bool((r.nearest_open_wa_distance_km>=0).all()))
print('notes word count',len((ws/'decision_note.md').read_text().split()))
print('output artifacts',[(n,(ws/n).exists(),(ws/n).stat().st_size) for n in ['results.csv','decision_note.md','analysis.py']])
print('exact nearest minima max tracts',r.nlargest(4,'nearest_open_wa_distance_km')[['GEOID','nearest_open_wa_distance_km','nearest_open_wa_hospital_id','nearest_open_wa_hospital_county']].to_dict('records'))
