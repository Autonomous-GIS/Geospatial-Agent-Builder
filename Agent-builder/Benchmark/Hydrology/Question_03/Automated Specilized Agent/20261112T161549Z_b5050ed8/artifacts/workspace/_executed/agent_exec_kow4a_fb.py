import os, pandas as pd, geopandas as gpd, json
from shapely.geometry import Point
base=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']
d=pd.read_csv(base+'/conestoga_gauge_daily_2021.csv',parse_dates=['date'])
print('site ids',d.site_no.unique(),[f'{int(x):08d}' for x in d.site_no.unique()]); print('columns agree',d['119618_00060_00003'].equals(d.discharge_cfs)); print('dates',d.date.min(),d.date.max(),len(d),d.date.diff().dropna().eq(pd.Timedelta(days=1)).all(),'flags',d['119618_00060_00003_cd'].value_counts().to_dict())
p=gpd.read_file(base+'/H02_regional.gpkg'); pt=gpd.read_file(base+'/conestoga_outlet.gpkg').geometry.iloc[0]
for _,r in p[p.geometry.intersects(pt)].iterrows(): print('intersects',r.get('huc8'),r.get('huc12'),r.get('name'),'contains=',r.geometry.contains(pt),'distance to boundary deg=',r.geometry.boundary.distance(pt),'area=',r.get('areasqkm'))
for path in ['conestoga_screening_summary.csv','conestoga_screening_hydrograph.png','skill_task_state.json']:
 f=os.path.join(w,path); print(path,os.path.exists(f),os.path.getsize(f) if os.path.exists(f) else None)
print(pd.read_csv(os.path.join(w,'conestoga_screening_summary.csv')).to_string(index=False))