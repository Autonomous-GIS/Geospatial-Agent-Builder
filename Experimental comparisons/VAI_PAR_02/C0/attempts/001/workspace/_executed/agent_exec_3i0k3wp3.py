import os, pandas as pd, geopandas as gpd, numpy as np
from pyproj import Geod
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
h=pd.read_csv(D/'hospitals.csv')
t=gpd.read_file(D/'tracts_fl.gpkg')
t=t[(t.STATEFP.astype(str).str.zfill(2)=='12')&(t.COUNTYFP.astype(str).str.zfill(3)=='086')].copy()
t['INTPTLAT']=pd.to_numeric(t.INTPTLAT); t['INTPTLON']=pd.to_numeric(t.INTPTLON)
fac=h[(h.state=='FL')&(h.county_fips==12086)].copy()
scenarios={
 'all_records': fac,
 'open_any_type': fac[fac.status.eq('OPEN')],
 'open_general_acute_care': fac[fac.status.eq('OPEN')&fac.type.eq('GENERAL ACUTE CARE')],
}
# geodesic distances from Census tract internal points to facility coordinate; tie by smallest ID
geod=Geod(ellps='WGS84')
out=pd.DataFrame({'GEOID':t.GEOID.astype(str),'NAMELSAD':t.NAMELSAD.astype(str),'INTPTLAT':t.INTPTLAT,'INTPTLON':t.INTPTLON})
for sn, fs in scenarios.items():
    ids=[]; types=[]; miles=[]
    for _, tr in t.iterrows():
        az1,az2,ds=geod.inv(np.full(len(fs),tr.INTPTLON),np.full(len(fs),tr.INTPTLAT),fs.longitude.to_numpy(),fs.latitude.to_numpy())
        j=np.lexsort((fs.hospital_id.to_numpy(),ds))[0]
        ids.append(int(fs.iloc[j].hospital_id)); types.append(fs.iloc[j]['type']); miles.append(float(ds[j]/1609.344))
    out[f'{sn}_nearest_hospital_id']=ids
    out[f'{sn}_nearest_type']=types
    out[f'{sn}_distance_miles']=miles
out.to_csv(W/'miami_facility_sensitivity.csv',index=False,float_format='%.6f')
print('tracts',len(out),'facility counts',{k:len(v) for k,v in scenarios.items()})
for sn in scenarios:
 d=out[f'{sn}_distance_miles']; print(sn, 'min/median/mean/p90/max', *(round(float(d.quantile(q)),3) for q in [0,.5,1] ), round(float(d.mean()),3),round(float(d.quantile(.9)),3))
print('CSV bytes',(W/'miami_facility_sensitivity.csv').stat().st_size, 'cols',list(out.columns))
print(out.head(3).to_string(index=False))