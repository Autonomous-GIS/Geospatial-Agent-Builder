import os,pandas as pd,geopandas as gpd
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
d=pd.read_csv(root/'acs_fl.csv',dtype={'GEOID':'string','county':'string'});g=gpd.read_file(root/'tracts_fl.gpkg')
x=d.loc[d.county.eq('086')]
a=g.loc[g.GEOID.str.startswith('12086')].to_crs('EPSG:3086').copy();a['area_km2']=a.geometry.area/1e6
z=a.merge(x[['GEOID','NAME','median_household_income_usd_est','total_population_est']],on='GEOID',validate='one_to_one')
print(z.nlargest(8,'area_km2')[['GEOID','area_km2','NAME','median_household_income_usd_est','total_population_est']].to_string(index=False))
print('missing estimates by pop:',z.loc[z.median_household_income_usd_est.isna(),['GEOID','NAME','total_population_est']].to_string(index=False))
print('number income present with zero pop:',z.loc[z.total_population_est.eq(0),['GEOID','NAME','median_household_income_usd_est','total_population_est']].head(12).to_string(index=False))