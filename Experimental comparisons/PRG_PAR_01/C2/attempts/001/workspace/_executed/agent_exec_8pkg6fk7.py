import os,pathlib,sys,pandas as pd,numpy as np, geopandas as gpd
from pyproj import Geod
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); d=pathlib.Path(os.environ['AGENT_DATA_DIR'])
out=pd.read_csv(w/'king_nearest_hospital.csv',dtype={'GEOID':str})
hs=pd.read_csv(d/'hospitals.csv'); lookup=hs[hs.status.eq('OPEN')].set_index('hospital_id')
tracts=gpd.read_file(d/'tracts_wa.gpkg'); king=tracts[(tracts.STATEFP=='53')&(tracts.COUNTYFP=='033')].copy(); king['GEOID']=king.GEOID.astype(str); king=king.set_index('GEOID')
geod=Geod(ellps='WGS84')
checks=[]
for i in [0,len(out)//2,len(out)-1]:
 row=out.iloc[i]; lat=float(king.loc[row.GEOID,'INTPTLAT']); lon=float(king.loc[row.GEOID,'INTPTLON'])
 _,_,ds=geod.inv(np.full(len(lookup),lon),np.full(len(lookup),lat),lookup.longitude.values,lookup.latitude.values)
 checks.append((row.GEOID, abs(ds.min()/1609.344-row.distance_miles),np.isclose(ds.min()/1609.344,row.distance_miles,atol=1e-10)))
print(checks)
print('csv records match tract geoids?',set(out.GEOID)==set(king.index),'matched hospitals open?',out.nearest_hospital_id.isin(lookup.index).all())
print(out.head(3).to_string(index=False))