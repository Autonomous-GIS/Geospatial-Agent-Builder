import numpy as np, pandas as pd, geopandas as gpd, os
D=os.environ['AGENT_DATA_DIR'];h=pd.read_csv(D+'/hospitals.csv');t=gpd.read_file(D+'/tracts_pa.gpkg'); ct=t[(t.STATEFP=='42')&(t.COUNTYFP=='027')].copy()
pa=h[(h.state=='PA')&(h.status=='OPEN')].copy(); local=pa[pa.county_fips==42027].copy()
def hav(lat1,lon1,lat2,lon2):
 r=6371.0088
 a1=np.radians(np.asarray(lat1,float))[:,None]; o1=np.radians(np.asarray(lon1,float))[:,None]
 a2=np.radians(np.asarray(lat2,float))[None,:]; o2=np.radians(np.asarray(lon2,float))[None,:]
 x=np.sin((a2-a1)/2)**2+np.cos(a1)*np.cos(a2)*np.sin((o2-o1)/2)**2
 return 2*r*np.arcsin(np.sqrt(x))
coords=ct[['INTPTLAT','INTPTLON']].astype(float)
def nearest(hh):
 d=hav(coords.INTPTLAT,coords.INTPTLON,hh.latitude,hh.longitude)
 ix=d.argmin(axis=1)
 return pd.DataFrame({'dist':d[np.arange(len(ix)),ix], 'row':ix})
a=nearest(local); b=nearest(pa)
out=ct[['GEOID','NAME']].reset_index(drop=True).join(a.add_prefix('local_')).join(b.add_prefix('pa_'))
for prefix, hs in [('local',local),('pa',pa)]:
 out[prefix+'_id']=[hs.iloc[i].hospital_id for i in out[prefix+'_row']]
 out[prefix+'_hospital']=[hs.iloc[i]['name'] for i in out[prefix+'_row']]
 out[prefix+'_county']=[hs.iloc[i].county for i in out[prefix+'_row']]
 out[prefix+'_type']=[hs.iloc[i]['type'] for i in out[prefix+'_row']]
out['savings']=out.local_dist-out.pa_dist
print('summary',out[['local_dist','pa_dist','savings']].describe().round(2).to_string())
print('changed', (out.local_id!=out.pa_id).sum(), 'outcounty', (out.pa_county!='Centre').sum(),'nonzero savings',(out.savings>0.01).sum())
print(out.sort_values('savings',ascending=False)[['GEOID','local_dist','local_hospital','local_type','pa_dist','pa_hospital','pa_county','pa_type','savings']].head(15).round(2).to_string(index=False))