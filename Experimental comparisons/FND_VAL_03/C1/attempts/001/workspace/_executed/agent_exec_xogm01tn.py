import os
from pathlib import Path
import pandas as pd, geopandas as gpd, numpy as np
root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE']); out.mkdir(exist_ok=True)
h=pd.read_csv(root/'hospitals.csv'); pop=pd.read_csv(root/'county_population.csv',dtype={'GEOID':str}); c=gpd.read_file(root/'counties.geojson')
c['GEOID']=c.GEOID.astype(str).str.zfill(5); c['STATEFP']=c.STATEFP.astype(str).str.zfill(2)
pop['GEOID']=pop.GEOID.astype(str).str.zfill(5)
az=c[c.STATEFP=='04'].merge(pop[['GEOID','population_2024']],on='GEOID',validate='one_to_one')
h['status_norm']=h.status.astype('string').str.strip().str.upper(); h['beds_num']=pd.to_numeric(h.beds,errors='coerce')
openh=h[h.status_norm.eq('OPEN') & h.latitude.notna() & h.longitude.notna()].copy()
assert openh.latitude.between(-90,90).all() and openh.longitude.between(-180,180).all()
assert not (openh.beds_num.dropna()<0).any()
g=gpd.GeoDataFrame(openh,geometry=gpd.points_from_xy(openh.longitude,openh.latitude),crs='EPSG:4326').to_crs('EPSG:5070')
azp=az.to_crs('EPSG:5070'); thresholds=[20,10]; sets={t:{} for t in thresholds}; rows=[]
for _,r in azp.iterrows():
 for t in thresholds:
  ix=np.flatnonzero(g.geometry.intersects(r.geometry.buffer(t*1000)).to_numpy()); s=g.iloc[ix]
  ids=set(s.hospital_id.astype(int)); sets[t][r.GEOID]=ids; missing=int(s.beds_num.isna().sum()); beds=float(s.beds_num.sum())
  rows.append({'GEOID':r.GEOID,'county':r.NAME,'distance_km':t,'population_2024':int(r.population_2024),'open_facilities':len(s),'facilities_with_recorded_beds':len(s)-missing,'facilities_missing_beds':missing,'recorded_beds':beds,'beds_per_1000_population':beds/int(r.population_2024)*1000,'facility_ids':';'.join(map(str,sorted(ids)))})
long=pd.DataFrame(rows)
w=long.pivot(index=['GEOID','county','population_2024'],columns='distance_km',values=['open_facilities','facilities_with_recorded_beds','facilities_missing_beds','recorded_beds','beds_per_1000_population','facility_ids'])
w.columns=[f'{a}_{int(b)}km' for a,b in w.columns]; w=w.reset_index().sort_values('GEOID')
w['beds_delta_10km_vs_20km']=w.recorded_beds_10km-w.recorded_beds_20km
w['rate_delta_10km_vs_20km']=w.beds_per_1000_population_10km-w.beds_per_1000_population_20km
w['rate_pct_change_10km_vs_20km']=np.divide(100*w.rate_delta_10km_vs_20km,w.beds_per_1000_population_20km,out=np.full(len(w),np.nan),where=w.beds_per_1000_population_20km.to_numpy()!=0)
w.to_csv(out/'county_service_accounts.csv',index=False)
statepop=int(az.population_2024.sum()); rec=[]
for t in thresholds:
 union=set().union(*sets[t].values()); assigned=sum(map(len,sets[t].values())); s=g[g.hospital_id.astype(int).isin(union)]
 azs=s[s.state.astype('string').str.upper().eq('AZ')]; exts=s[~s.state.astype('string').str.upper().eq('AZ')]
 allaz=g[g.state.astype('string').str.upper().eq('AZ')]
 metrics=[
 ('Sum of county account facility assignments',assigned,'facility-assignments','Counts facility once per county account; duplicates remain.'),
 ('Sum of county-account recorded beds',float(long[long.distance_km==t].recorded_beds.sum()),'bed-assignments','Repeated across counties wherever an account includes the facility.'),
 ('Unique OPEN facilities in union of county accounts',len(union),'facilities','Deduplicated hospital_id across all Arizona county accounts.'),
 ('Unique-union recorded beds',float(s.beds_num.sum()),'beds','Each matched facility once; missing bed records contribute no recorded beds.'),
 ('Unique-union facilities with missing beds',int(s.beds_num.isna().sum()),'facilities','OPEN union facilities without a recorded bed count.'),
 ('Unique union Arizona-located OPEN facilities',len(azs),'facilities','AZ state-tagged records in the county-account union.'),
 ('Unique union Arizona-located recorded beds',float(azs.beds_num.sum()),'beds','AZ state-tagged beds in union; deduplicated.'),
 ('Unique union non-Arizona OPEN facilities',len(exts),'facilities','Nearby cross-border facilities assigned to Arizona counties.'),
 ('Unique union non-Arizona recorded beds',float(exts.beds_num.sum()),'beds','Recorded beds of nearby non-AZ facilities.'),
 ('Arizona-located OPEN facilities (full state inventory in input)',len(allaz),'facilities','All OPEN state-tagged AZ records, irrespective of buffer match.'),
 ('Arizona-located recorded beds (full state inventory in input)',float(allaz.beds_num.sum()),'beds','In-state recorded beds; missing-bed records omitted.'),
 ('Arizona-located recorded beds per 1,000 residents',float(allaz.beds_num.sum())/statepop*1000,'beds per 1,000 residents','Full state-tagged AZ inventory / summed 2024 AZ county population; not sum of county rates.'),
 ('Unique county-union recorded beds per 1,000 Arizona residents',float(s.beds_num.sum())/statepop*1000,'beds per 1,000 residents','Buffer-union indicator; includes out-of-state hospitals and is not an in-state supply rate.'),
 ('Arizona population denominator',statepop,'residents','Sum of population_2024 across Arizona counties.')]
 for name,val,units,note in metrics: rec.append({'distance_km':t,'measure':name,'value':val,'units':units,'interpretation':note})
pd.DataFrame(rec).to_csv(out/'statewide_reconciliation.csv',index=False)
print('county rows',len(w),'population',statepop)
print(w[['county','open_facilities_20km','facilities_missing_beds_20km','recorded_beds_20km','beds_per_1000_population_20km','open_facilities_10km','recorded_beds_10km','beds_per_1000_population_10km','rate_pct_change_10km_vs_20km']].to_string(index=False))
print('\nKEY RECON')
rr=pd.DataFrame(rec); print(rr[rr.measure.isin(['Sum of county-account recorded beds','Unique-union recorded beds','Arizona-located recorded beds (full state inventory in input)','Arizona-located recorded beds per 1,000 residents','Unique OPEN facilities in union of county accounts','Unique union non-Arizona recorded beds'])].to_string(index=False))
print('outputs',[(p.name,p.stat().st_size) for p in out.glob('*.csv')])