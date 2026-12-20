import os,json,numpy as np,pandas as pd,rasterio
from pathlib import Path
from rasterio.io import MemoryFile
from rasterio.mask import mask
from rasterio.transform import from_origin
from shapely.geometry import box, mapping
W=Path(os.environ['AGENT_WORKSPACE'])
t=pd.read_csv(W/'tract_accounts.csv',dtype={'tract_geoid':'string','county_fips':'string','STATEFP':'string','COUNTYFP':'string','TRACTCE':'string'})
c=pd.read_csv(W/'county_reconciliation.csv',dtype={'county_geoid':'string'})
assert len(t)==3446 and t.tract_geoid.is_unique and t.tract_geoid.str.len().eq(11).all()
assert t.STATEFP.str.len().eq(2).all() and t.COUNTYFP.str.len().eq(3).all() and t.TRACTCE.str.len().eq(6).all()
assert len(c)==67 and c.county_geoid.is_unique
assert np.isclose(t.tract_population_est.sum(),c.tract_population_sum.sum())
assert np.isclose(t.developed_pixel_count.sum(),c.tract_developed_pixel_count.sum())
assert int(c.tract_minus_county_population.sum())==-60112
assert int(c.tract_minus_direct_developed_pixels.sum())==23607
assert int(c.overlap_excess_pixels.sum())==0
assert int(c.tract_only_outside_county_developed_pixels.sum()-c.county_only_uncovered_developed_pixels.sum())==23607
assert np.isclose(t.developed_area_km2.sum(),t.developed_pixel_count.sum()*.0009)
assert np.isclose(c.direct_developed_area_km2.sum(),c.direct_county_developed_pixel_count.sum()*.0009)
# Tiny synthetic raster check: one 30m cell in a matching polygon; center rule includes it once.
arr=np.array([[21,41],[24,11]],dtype='uint8'); transform=from_origin(0,60,30,30)
with MemoryFile() as mem:
 with mem.open(driver='GTiff',height=2,width=2,count=1,dtype='uint8',crs='EPSG:5070',transform=transform,nodata=0) as ds:
  ds.write(arr,1)
  out=mask(ds,[mapping(box(0,30,30,60))],crop=True,all_touched=False,filled=False)[0][0]
  assert int(np.isin(out.compressed(),[21,22,23,24]).sum())==1
print('PASS: saved output row/key/ID formatting; statewide totals; pixel residual decomposition; area arithmetic; tiny raster center-in-polygon fixture')
print('Counts/sums',len(t),len(c),int(t.tract_population_est.sum()),int(c.independent_county_population_2024.sum()),int(t.developed_pixel_count.sum()),int(c.direct_county_developed_pixel_count.sum()))
print('Artifacts',[(x.name,x.stat().st_size) for x in [W/'tract_accounts.csv',W/'county_reconciliation.csv',W/'workflow.md',W/'skill_task_state.json']])
