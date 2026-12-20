import geopandas as gpd,pandas as pd, pathlib,os
r=pathlib.Path(os.environ['AGENT_DATA_DIR']);w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
res=pd.read_csv(w/'results.csv'); print(res.to_string(index=False))
# recreate tract distances from script logic, list extremes and thresholds
import importlib.util
spec=importlib.util.spec_from_file_location('a',w/'analysis.py'); a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
# standalone recreate nearest
h=pd.read_csv(r/'hospitals.csv'); h=h[(h.state=='WA')&(h.status=='OPEN')].dropna(subset=['latitude','longitude']); hg=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs=4326).to_crs(32610)
t=gpd.read_file(r/'tracts_wa.gpkg'); t=t[t.GEOID.str[:5].isin(['53033','53053'])].copy(); pts=gpd.GeoDataFrame(t[['GEOID','NAME','COUNTYFP']],geometry=t.representative_point(),crs=4326).to_crs(32610); n=gpd.sjoin_nearest(pts,hg[['hospital_id','geometry']],how='left',distance_col='m').groupby('GEOID').m.min(); t=t.merge((n/1000).rename('km'),on='GEOID')
for fp, nm in [('033','King'),('053','Pierce')]:
 x=t[t.COUNTYFP==fp].sort_values('km'); print('\n',nm,'closest');print(x[['GEOID','NAME','km']].head(5).to_string(index=False));print('farthest');print(x[['GEOID','NAME','km']].tail(10).sort_values('km',ascending=False).to_string(index=False))
print('county road QA',__import__('json').load(open(w/'qa_summary.json'))['roads'])