import os,pandas as pd,numpy as np,json
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
t=pd.read_csv(W/'tract_accounts.csv',dtype={'tract_geoid':str,'county_fips':str,'STATEFP':str,'COUNTYFP':str,'TRACTCE':str}); c=pd.read_csv(W/'county_reconciliation.csv',dtype={'county_geoid':str})
assert len(t)==3446 and t.tract_geoid.nunique()==3446 and all(t.tract_geoid.str.len()==11)
assert len(c)==67 and c.county_geoid.nunique()==67
assert int(t.tract_population_est.sum())==int(c.tract_population_sum.sum())==13018639
assert int(c.independent_county_population_2024.sum())==13078751
assert np.isclose(t.developed_area_km2.sum(),17729.5572)
assert np.isclose(c.direct_developed_area_km2.sum(),17708.3109)
assert int(c.tract_minus_direct_developed_pixels.sum())==int(t.developed_pixel_count.sum()-c.direct_county_developed_pixel_count.sum())==23607
assert int(c.overlap_excess_pixels.sum())==0
assert int(t.geometry_center_pixel_count.sum()-t.raster_nodata_pixel_count.sum())==int(t.raster_pixel_count.sum())
assert int(c.direct_county_center_pixel_count.sum()-c.direct_county_nodata_pixel_count.sum())==int(c.direct_county_raster_pixel_count.sum())
assert int(c.tract_center_pixel_count_sum.sum()-c.tract_nodata_pixel_count_sum.sum())==int(c.tract_raster_pixel_count.sum())
assert int(c.tract_only_outside_county_developed_pixels.sum()-c.county_only_uncovered_developed_pixels.sum())==23607
for f in ['tract_accounts.csv','county_reconciliation.csv','workflow.md','skill_task_state.json']: assert (W/f).exists() and (W/f).stat().st_size>0
print('FINAL VALIDATION PASS',len(t),len(c),'popdiff',int(c.tract_minus_county_population.sum()),'landdiffkm2',round(float(c.developed_difference_km2.sum()),6),'nodata',int(c.direct_county_nodata_pixel_count.sum()),int(c.tract_nodata_pixel_count_sum.sum()))
