import os,pandas as pd,geopandas as gpd,numpy as np
D=os.environ['AGENT_DATA_DIR']; a=pd.read_csv(os.path.join(D,'acs_fl.csv'),dtype={'GEOID':'string','state':'string','county':'string','tract':'string'}); g=gpd.read_file(os.path.join(D,'tracts_fl.gpkg'))
print('ACS NAME sample',a.NAME.head(3).tolist()); print('Geo names sample',g.NAME.head(3).tolist())
for col,mask in [('income_null',a.median_household_income_usd_est.isna()),('pop_zero',a.total_population_est.eq(0)),('poverty_universe_zero',a.poverty_universe_est.eq(0)),('aland_zero',g.ALAND.eq(0)),('water_only',g.ALAND.eq(0))]:
 if mask.any(): print(col,mask.sum(),(a if len(mask)==len(a) else g).loc[mask].head(15).to_string(index=False)[:3000])
# extent and county-code mismatch with geoid keys checked. ACS name rows parse
print('NAME null/blank',a.NAME.isna().sum(),(a.NAME.str.strip()=='').sum()); print('GEO names blank',g.NAME.isna().sum())
print('acs NAME unique count',a.NAME.nunique()); print('geometry area min/max deg',g.geometry.area.min(),g.geometry.area.max())
# compare relevant property counts by counties
print('feature counts counties',g.groupby('COUNTYFP').size().describe().to_dict())
print('zero population ids',a.loc[a.total_population_est.eq(0),['GEOID','NAME','poverty_universe_est','below_poverty_est']].to_dict('records'))
