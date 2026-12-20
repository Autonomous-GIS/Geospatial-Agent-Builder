import os,pandas as pd,numpy as np,geopandas as gpd,json
from pathlib import Path
from scipy.spatial import cKDTree
from pyproj import Transformer
w=Path(os.environ['AGENT_WORKSPACE']); r=Path(os.environ['AGENT_DATA_DIR']); out=pd.read_csv(w/'miami_access_sensitivity.csv',dtype={'GEOID':str})
t=gpd.read_file(r/'tracts_fl.gpkg'); mi=t[(t.STATEFP.astype(str).str.zfill(2)=='12')&(t.COUNTYFP.astype(str).str.zfill(3)=='086')].copy(); mi['GEOID']=mi.GEOID.astype(str).str.zfill(11)
h=pd.read_csv(r/'hospitals.csv',low_memory=False); hos=h[(h.state=='FL')&(h.status=='OPEN')&(h.type=='GENERAL ACUTE CARE')].dropna(subset=['latitude','longitude']).copy(); hos.hospital_id=hos.hospital_id.astype(str)
tr=Transformer.from_crs('EPSG:4326','EPSG:26917',always_xy=True); ox,oy=tr.transform(pd.to_numeric(mi.INTPTLON).to_numpy(),pd.to_numeric(mi.INTPTLAT).to_numpy()); hx,hy=tr.transform(hos.longitude.to_numpy(),hos.latitude.to_numpy()); origins=np.c_[ox,oy]; facilities=np.c_[hx,hy]
tree=cKDTree(facilities); d,ix=tree.query(origins,k=1); n5=np.array([len(tree.query_ball_point(p,5*1609.344)) for p in origins]); n10=np.array([len(tree.query_ball_point(p,10*1609.344)) for p in origins])
calc=pd.DataFrame({'GEOID':mi.GEOID.to_numpy(),'calc_d_m':d,'calc_id':hos.iloc[ix].hospital_id.to_numpy(),'calc_n5':n5,'calc_n10':n10})
v=out.merge(calc,on='GEOID',validate='one_to_one')
print('nearest max abs diff m',float(np.abs(v.nearest_distance_mi*1609.344-v.calc_d_m).max()))
print('nearest ID mismatch count (possible exact ties)',int((v.nearest_hospital_id!=v.calc_id).sum()))
print('threshold count mismatch',int(((v.open_general_acute_hospitals_within_5mi!=v.calc_n5)|(v.open_general_acute_hospitals_within_10mi!=v.calc_n10)).sum()))
print('summary',json.dumps({'n':len(out),'5mi tracts':int(out.within_5mi.sum()),'10mi tracts':int(out.within_10mi.sum()),'5mi pop':int(out.loc[out.within_5mi,'population_est'].sum()),'10mi pop':int(out.loc[out.within_10mi,'population_est'].sum()),'pop total':int(out.population_est.sum()),'outside5':int((~out.within_5mi).sum()),'outside10':int((~out.within_10mi).sum())}))
print('max distance row',out.loc[out.nearest_distance_mi.idxmax(),['GEOID','tract_name','nearest_distance_mi','nearest_hospital_id','nearest_hospital_name']].to_dict())
print('inputs', [str(p.relative_to(r)) for p in r.rglob('*') if p.is_file()])