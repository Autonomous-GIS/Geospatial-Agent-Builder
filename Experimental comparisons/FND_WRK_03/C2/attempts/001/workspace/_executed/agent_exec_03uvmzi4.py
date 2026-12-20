import pandas as pd,os
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); co=pd.read_csv(W/'county_reconciliation.csv')
print('land:',co.direct_developed_area_km2.sum(),co.tract_developed_area_km2.sum(),co.developed_difference_km2.sum(),co.direct_county_developed_pixel_count.sum(),co.tract_developed_pixel_count.sum())
print('pop:',co.tract_population_sum.sum(),co.independent_county_population_2024.sum(),co.tract_minus_county_population.sum(),co.population_difference_pct_of_county.sum())
print('nonzero overlap',co.overlap_excess_pixels.sum(),co.overlap_excess_pixels.max())
for gid in ['42119','42045','42101','42029','42091','42133','42041','42103','42059']:
 print(co.loc[co.county_geoid==gid,['county_geoid','county_name','tract_count','tract_population_sum','independent_county_population_2024','tract_minus_county_population','population_difference_pct_of_county','direct_developed_area_km2','tract_developed_area_km2','developed_difference_km2','developed_difference_pct_of_direct','tract_only_outside_county_developed_pixels','county_only_uncovered_developed_pixels']].to_string(index=False))
print('state percent pop diff',(co.tract_population_sum.sum()/co.independent_county_population_2024.sum()-1)*100,'land pct',(co.tract_developed_area_km2.sum()/co.direct_developed_area_km2.sum()-1)*100)
print('land gross areas',co.tract_only_outside_county_developed_pixels.sum()*.0009,co.county_only_uncovered_developed_pixels.sum()*.0009)
