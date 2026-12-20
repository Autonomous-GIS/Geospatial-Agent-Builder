# quick totals based on calculations above re-create concise
import pandas as pd, geopandas as gpd, pathlib, os
from pyproj import Geod
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); t=gpd.read_file(D/'tracts_pa.gpkg'); a=pd.read_csv(D/'acs_pa.csv',dtype={'GEOID':str}); h=pd.read_csv(D/'hospitals.csv');
c=t[(t.STATEFP=='42')&(t.COUNTYFP=='027')].copy(); c.GEOID=c.GEOID.astype(str).str.zfill(11); a.GEOID=a.GEOID.astype(str).str.zfill(11); c=c.merge(a[['GEOID','total_population_est']],on='GEOID'); op=h[h.status.astype(str).str.strip().str.upper().eq('OPEN')].dropna(subset=['latitude','longitude'])
geod=Geod(ellps='WGS84'); rows=[]
for _,x in c.iterrows():
 lat=float(x.INTPTLAT); lon=float(x.INTPTLON); _,_,d=geod.inv([lon]*len(op),[lat]*len(op),op.longitude.values,op.latitude.values); n=sum(d<=10000); rows.append((x.GEOID,x.total_population_est,n))
r=pd.DataFrame(rows,columns=['id','pop','n']); linked=r[r.n>0]; rel=(r.pop*r.n).sum(); ded=linked['pop'].sum()
print('all pop',r['pop'].sum(),'linked pop',ded,'rel sum',rel,'excess',rel-ded,'ratio',rel/ded,'pct excess',100*(rel-ded)/ded)
print('matched count',len(linked),'multiple count',(r.n>1).sum(),'not linked pop',r.loc[r.n==0,'pop'].sum())
print(r[r.n>1].to_string(index=False))