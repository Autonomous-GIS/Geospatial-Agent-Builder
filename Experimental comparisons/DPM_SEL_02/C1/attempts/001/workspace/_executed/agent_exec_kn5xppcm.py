import os,pandas as pd, geopandas as gpd
base=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(os.path.join(base,'tracts_wa.gpkg'),layer='tracts'); d=pd.read_csv(os.path.join(base,'acs_wa.csv'),dtype='string',low_memory=False)
b=g[(g.STATEFP=='53')&(g.COUNTYFP=='033')].copy(); a=d[(d.state=='53')&(d.county=='033')].copy()
bset=set(b.GEOID); aset=set(a.GEOID)
print(len(b),len(a),'boundary only',len(bset-aset), sorted(bset-aset)[:20], 'acs only',len(aset-bset),sorted(aset-bset)[:20])
for c in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']:
 a[c]=pd.to_numeric(a[c],errors='coerce')
print('King null',a.isna().sum().to_dict())
print('below exceeds universe',sum(a.below_poverty_est>a.poverty_universe_est),'population zeros',sum(a.total_population_est==0),'poverty zero denom',sum(a.poverty_universe_est==0))
print('negative', {c:int((a[c]<0).sum()) for c in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']})