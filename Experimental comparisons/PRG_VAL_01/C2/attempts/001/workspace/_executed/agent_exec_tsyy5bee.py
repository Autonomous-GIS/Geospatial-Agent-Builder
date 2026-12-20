import os,pathlib,pandas as pd, geopandas as gpd,re
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); a=pd.read_csv(r/'acs_pa.csv',dtype=str,keep_default_na=False); g=gpd.read_file(r/'tracts_pa.gpkg')
m=a.merge(g[['GEOID','NAME','NAMELSAD','STATEFP','COUNTYFP','TRACTCE']],on='GEOID',suffixes=('_acs','_geo'))
print('name samples',m[['NAME_acs','NAME_geo','NAMELSAD']].head(12).to_string(index=False))
print('tract comps errors',((a.state+a.county+a.tract)!=a.GEOID).sum())
# constraints
import numpy as np
nums={c:pd.to_numeric(a[c].replace('',np.nan),errors='coerce') for c in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']}
for label,mask in [('poverty universe > pop',nums['poverty_universe_est']>nums['total_population_est']),('below > universe',nums['below_poverty_est']>nums['poverty_universe_est']),('negative population',nums['total_population_est']<0),('negative income',nums['median_household_income_usd_est']<0),('negative poverty universe',nums['poverty_universe_est']<0),('negative below',nums['below_poverty_est']<0)]:
 print(label,int(mask.sum()),m.loc[mask,['GEOID','NAME_acs']].head(3).to_dict('records'))
print('income blanks rows',a[a.median_household_income_usd_est==''][['GEOID','NAME']].head(10).to_dict('records'))
# geographic constraints state county/tract matches and naming exact expected from display
print('geo component mismatches', ((m.STATEFP.astype(str)!=a.state)|(m.COUNTYFP.astype(str)!=a.county)|(m.TRACTCE.astype(str)!=a.tract)).sum())
print('county number labels sample names',m.NAME_acs.iloc[-1],m.NAME_geo.iloc[-1],m.NAMELSAD.iloc[-1])