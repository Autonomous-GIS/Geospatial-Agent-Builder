import os,json
from pathlib import Path
import pandas as pd, geopandas as gpd, numpy as np
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
# normalize CSV code fields and integer-valued counts
tr=pd.read_csv(W/'tract_accounts.csv',dtype={'tract_geoid':'string','county_fips':'string'})
tr['STATEFP']=tr.STATEFP.astype(int).map(lambda x:f'{x:02d}')
tr['COUNTYFP']=tr.COUNTYFP.astype(int).map(lambda x:f'{x:03d}')
tr['TRACTCE']=tr.TRACTCE.astype(int).map(lambda x:f'{x:06d}')
tr['tract_population_est']=tr.tract_population_est.astype('int64')
tr.to_csv(W/'tract_accounts.csv',index=False,float_format='%.6f')
co=pd.read_csv(W/'county_reconciliation.csv',dtype={'county_geoid':'string'})
co=co.rename(columns={
 'overlap_excess':'overlap_excess_pixels',
 'tract_only_outside_county':'tract_only_outside_county_developed_pixels',
 'county_only_uncovered':'county_only_uncovered_developed_pixels',
 'outside_minus_gap':'tract_union_minus_county_developed_pixels',
 'union_minus_direct':'tract_union_minus_direct_developed_pixels'})
# sorted for stable output
co=co.sort_values('county_geoid')
co.to_csv(W/'county_reconciliation.csv',index=False,float_format='%.6f')
