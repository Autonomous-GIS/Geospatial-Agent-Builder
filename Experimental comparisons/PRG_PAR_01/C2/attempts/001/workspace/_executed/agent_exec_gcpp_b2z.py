import os,pathlib,sys,pandas as pd,numpy as np
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); d=pathlib.Path(os.environ['AGENT_DATA_DIR'])
sys.path.insert(0,str(w)); from nearest_hospital import assign_nearest_hospitals
out=pd.read_csv(w/'king_nearest_hospital.csv'); hs=pd.read_csv(d/'hospitals.csv')
print('rows',len(out),'unique tracts',out.GEOID.nunique(),'columns',out.columns.tolist())
print('classification counts', {c:out[c].value_counts().to_dict() for c in out.columns if c.startswith('classification_')})
print('distance miles min median max',out.distance_miles.min(),out.distance_miles.median(),out.distance_miles.max(),'ties',out.nearest_tie_count.value_counts().to_dict())
lookup=hs[hs.status.eq('OPEN')].set_index('hospital_id')
print('matched all open?',out.nearest_hospital_id.isin(lookup.index).all(),'matched IDs',out.nearest_hospital_id.nunique())
# independently brute force first, middle, last rows against all OPEN records
from pyproj import Geod
g=__import__('geopandas').read_file(d/'tracts_wa.gpkg')
king=g[(g.STATEFP=='53')&(g.COUNTYFP=='033')].set_index('GEOID')
geod=Geod(ellps='WGS84')
for i in [0,len(out)//2,len(out)-1]:
 row=out.iloc[i]; lat=float(king.loc[row.GEOID,'INTPTLAT']); lon=float(king.loc[row.GEOID,'INTPTLON'])
 _,_,ds=geod.inv(np.full(len(lookup),lon),np.full(len(lookup),lat),lookup.longitude.values,lookup.latitude.values)
 expected=ds.min()/1609.344
 print(row.GEOID,'computed diff miles',abs(expected-row.distance_miles),'selected minimum?',np.isclose(expected,row.distance_miles,atol=1e-10))
print('sample\n',out.head(3).to_string(index=False))