import os, pathlib, sys, subprocess, pandas as pd, numpy as np, geopandas as gpd
from pyproj import Geod
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); data=pathlib.Path(os.environ['AGENT_DATA_DIR'])
assert all((w/f).is_file() for f in ['nearest_hospital.py','king_nearest_hospital.csv','test_nearest.py'])
# Run test suite once more on final code.
p=subprocess.run([sys.executable,'-m','unittest','-v','test_nearest.py'],cwd=w,text=True,capture_output=True)
print(p.stdout); print(p.stderr); assert p.returncode==0
# Full validation: each selected result equals independently iterated direct inverse minimum.
out=pd.read_csv(w/'king_nearest_hospital.csv',dtype={'GEOID':str})
tracts=gpd.read_file(data/'tracts_wa.gpkg')
king=tracts[(tracts.STATEFP=='53')&(tracts.COUNTYFP=='033')].copy(); king['GEOID']=king.GEOID.astype(str); king=king.set_index('GEOID')
h=pd.read_csv(data/'hospitals.csv'); h=h[h.status.str.strip().str.upper()=='OPEN']
geod=Geod(ellps='WGS84'); lookup={int(r.hospital_id):r for r in h.itertuples()}
max_err=0; wrong_ids=0
for row in out.itertuples(index=False):
 lat=float(king.loc[row.GEOID,'INTPTLAT']); lon=float(king.loc[row.GEOID,'INTPTLON'])
 ds=[]
 for hr in h.itertuples(index=False):
  _,_,m=geod.inv(lon,lat,float(hr.longitude),float(hr.latitude)); ds.append((m/1609.344,hr.hospital_id))
 best=min(x[0] for x in ds)
 max_err=max(max_err,abs(best-row.distance_miles))
 if not np.isclose(best,row.distance_miles,rtol=0,atol=1e-8): wrong_ids+=1
 # matched record must have the actual selected coords and match distance
 hr=lookup[int(row.nearest_hospital_id)]
 _,_,chosen_m=geod.inv(lon,lat,float(hr.longitude),float(hr.latitude))
 if not np.isclose(chosen_m/1609.344,row.distance_miles,rtol=0,atol=1e-8): wrong_ids+=1
print('full reference check n=',len(out),'max absolute miles error=',max_err,'bad=',wrong_ids)
assert len(out)==495 and out.GEOID.nunique()==495 and wrong_ids==0
print('near/far',out.classification_10_mi.value_counts().to_dict(),out.classification_25_mi.value_counts().to_dict())