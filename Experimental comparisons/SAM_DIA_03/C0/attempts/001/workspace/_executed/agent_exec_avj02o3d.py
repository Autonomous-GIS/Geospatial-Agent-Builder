# concise precise outlier records
import pandas as pd, numpy as np, geopandas as gpd,os
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv'); t=gpd.read_file(D+'/tracts_pa.gpkg'); ct=t[(t.STATEFP=='42')&(t.COUNTYFP=='027')].copy().reset_index(drop=True); pa=h[(h.state=='PA')&(h.status=='OPEN')].reset_index(drop=True); local=pa[pa.county_fips==42027].reset_index(drop=True)
def calc(hh):
 lat=np.radians(ct.INTPTLAT.astype(float).values[:,None]); lon=np.radians(ct.INTPTLON.astype(float).values[:,None]); la2=np.radians(hh.latitude.to_numpy()[None,:]); lo2=np.radians(hh.longitude.to_numpy()[None,:]); q=np.sin((la2-lat)/2)**2+np.cos(lat)*np.cos(la2)*np.sin((lo2-lon)/2)**2; d=2*6371.0088*np.arcsin(np.sqrt(q)); ix=d.argmin(axis=1); return d[np.arange(len(ix)),ix],ix
x,i=calc(local);y,j=calc(pa)
for n in np.where(np.abs(x-y)>.001)[0]:
 print(ct.iloc[n].GEOID, round(x[n],3), local.iloc[i[n]][['hospital_id','county','type']].to_dict(),round(y[n],3),pa.iloc[j[n]][['hospital_id','county','type']].to_dict(),round(x[n]-y[n],3))
print('means medians',np.mean(x),np.mean(y),np.median(x-y), 'counts',len(ct),len(pa),len(local))