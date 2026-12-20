import pandas as pd, geopandas as gpd, os,json
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR']);a=pd.read_csv(p/'acs_tx.csv',dtype={'GEOID':str});a['GEOID']=a.GEOID.str.zfill(11)
g=gpd.read_file(p/'tracts_tx.gpkg',where="STATEFP = '48' AND COUNTYFP = '201'")
m=g.merge(a,on='GEOID',how='left',indicator=True,validate='one_to_one');
for c in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']:m[c]=pd.to_numeric(m[c],errors='coerce')
print(m.loc[m.poverty_universe_est<=0,['GEOID','total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']].to_string(index=False))
print('zero denom area pop',m.loc[m.poverty_universe_est<=0,['GEOID','ALAND','total_population_est']].to_string(index=False))
# categories validity: estimate income and poverty valid denominator positive; rate numerator denom bound. 
m['poverty_ok']=m.poverty_universe_est.gt(0)&m.below_poverty_est.ge(0)&m.below_poverty_est.le(m.poverty_universe_est)
m['income_ok']=m.median_household_income_usd_est.notna()
m['usable']=m.poverty_ok&m.income_ok
print('categories',m.groupby(['poverty_ok','income_ok']).agg(n=('GEOID','size'),pop=('total_population_est','sum'),area=('ALAND','sum')).to_string())
print('usable',m.usable.sum(),m.loc[m.usable,'total_population_est'].sum(),m.loc[m.usable,'ALAND'].sum())
print('totals',m.total_population_est.sum(),m.ALAND.sum())
# county geometry check
co=json.load(open(p/'counties.geojson')); cf=next(x for x in co['features'] if x['properties'].get('GEOID')=='48201')
cg=gpd.GeoDataFrame([cf['properties']],geometry=[gpd.GeoSeries.from_geojson if False else None])