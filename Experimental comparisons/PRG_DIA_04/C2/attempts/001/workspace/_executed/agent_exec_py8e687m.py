import geopandas as gpd,pandas as pd,pathlib,os
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); W=pathlib.Path(os.environ['AGENT_WORKSPACE']); t=gpd.read_file(D/'tracts_pa.gpkg'); r=pd.read_csv(W/'results.csv'); p=[]
for _,x in r.iterrows():
 if x.n_open_hospitals_within_10km:
  for item in x.nearby_facilities.split('; '):
   hid=int(item.split(':')[0]); p.append((x.GEOID,hid,int(x.total_population_est)))
p=pd.DataFrame(p,columns=['GEOID','hospital_id','population']); h=pd.read_csv(D/'hospitals.csv'); print(p.groupby('hospital_id').agg(pairs=('GEOID','size'),unique_tracts=('GEOID','nunique'), linked_population=('population','sum')).to_string());
centre=t[(t.STATEFP=='42')&(t.COUNTYFP=='027')].copy();
from shapely.geometry import Point
coords=[]
for _,x in centre.iterrows(): coords.append(x.geometry.covers(Point(float(x.INTPTLON),float(x.INTPTLAT))))
print('points covered by source tract geom',sum(coords),'of',len(coords),'invalid',(~centre.geometry.is_valid).sum(),'null',centre.geometry.isna().sum(),'empty',centre.geometry.is_empty.sum(),'crs',centre.crs)
