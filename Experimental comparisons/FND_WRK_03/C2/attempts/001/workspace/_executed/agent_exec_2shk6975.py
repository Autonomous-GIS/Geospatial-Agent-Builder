import pandas as pd,os
from pathlib import Path
co=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'county_reconciliation.csv',dtype={'county_geoid':str});
for gid in ['42119','42045','42101','42029','42091','42133','42041','42103','42059']:
 r=co[co.county_geoid==gid].iloc[0]; print(gid,r.county_name,'tractpop',int(r.tract_population_sum),'county pop',int(r.independent_county_population_2024),'pdiff',int(r.tract_minus_county_population),'ppct',round(r.population_difference_pct_of_county,2),'land direct',round(r.direct_developed_area_km2,2),'tract',round(r.tract_developed_area_km2,2),'land diff',round(r.developed_difference_km2,2),'landpct',round(r.developed_difference_pct_of_direct,2))
