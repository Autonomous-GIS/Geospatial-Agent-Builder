import os, pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
from pyproj import Geod
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
# Independent per-origin/vector over facilities audit, separate from chunked matrix script.
t=gpd.read_file(d/'tracts_wa.gpkg',layer='tracts'); a=pd.read_csv(d/'acs_wa.csv',dtype={'GEOID':str}); h=pd.read_csv(d/'hospitals.csv')
t['GEOID']=t.GEOID.astype(str); x=t.merge(a,on='GEOID',validate='one_to_one')
x=x[(x.STATEFP.astype(str).str.zfill(2)=='53')&(x.COUNTYFP.astype(str).str.zfill(3)=='033')].copy()
x=x[(x.poverty_universe_est>0)&(x.total_population_est>0)].copy(); x['rate']=x.below_poverty_est/x.poverty_universe_est
med=x.rate.median(); x['group']=np.where(x.rate>=med,'Higher poverty (at/above median)','Lower poverty (below median)')
h=h[(h.state=='WA')&(h.status=='OPEN')].dropna(subset=['latitude','longitude'])
g=Geod(ellps='WGS84'); rp=x.geometry.representative_point(); hs_lon=h.longitude.to_numpy(); hs_lat=h.latitude.to_numpy()
dist=[]; near=[]
for p in rp:
    _,_,ds=g.inv(np.full(len(hs_lon),p.x),np.full(len(hs_lon),p.y),hs_lon,hs_lat)
    ix=int(np.argmin(ds)); dist.append(ds[ix]/1000); near.append(ix)
x['d_km']=dist
s=pd.read_csv(w/'association_check.csv')
print('counts tract/eligible hospital',len(x),len(h),'median',repr(med),'source data minmax coords',h.longitude.min(),h.longitude.max(),h.latitude.min(),h.latitude.max())
print('WA OPEN status/type counts',h.type.value_counts().to_dict())
for gp in ['Higher poverty (at/above median)','Lower poverty (below median)']:
 z=x[x.group==gp]; weighted=np.average(z.d_km,weights=z.total_population_est)
 row=s[s.comparison==gp].iloc[0]
 print(gp,'n',len(z),'pop',int(z.total_population_est.sum()),'independent mean',weighted,'csv',row.population_weighted_mean_nearest_distance_km,'max nearest',z.d_km.max())
print('contrast',np.average(x[x.group.str.startswith('Higher')].d_km,weights=x[x.group.str.startswith('Higher')].total_population_est)-np.average(x[x.group.str.startswith('Lower')].d_km,weights=x[x.group.str.startswith('Lower')].total_population_est))
print('max origin dist and nearest id',x.GEOID.iloc[int(np.argmax(dist))],h.iloc[near[int(np.argmax(dist))]].hospital_id)
print('note words',len((w/'decision_note.md').read_text().split()))
print('required files',[ (n,(w/n).exists(),(w/n).stat().st_size if (w/n).exists() else None) for n in ['association_check.csv','decision_note.md','analysis.py']])