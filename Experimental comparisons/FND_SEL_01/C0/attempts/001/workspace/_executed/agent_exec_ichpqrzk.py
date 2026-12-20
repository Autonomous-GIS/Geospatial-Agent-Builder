import os
W=os.environ['AGENT_WORKSPACE']
note='''# Centre County hospital proximity — method note

## Deliverables and interpretation

- `tract_proximity.csv` contains one row for each of the **41 Centre County census tracts** (tract GEOIDs beginning `42027`). The primary proximity indicator is straight-line distance from each tract's Census internal point to the nearest **OPEN, GENERAL ACUTE CARE** hospital in the supplied inventory. It also reports the number of such hospitals within 10 and 25 miles.
- `county_context.csv` summarizes facilities whose inventory county FIPS is Centre County (`42027`): **3 inventory records, all open; 1 general acute-care and 2 non-acute facilities** (one psychiatric and one rehabilitation). The count is a facility-location count from this inventory, not a count of all services available to county residents.

## Method

Tract internal-point latitude/longitude fields (`INTPTLAT`, `INTPTLON`) in `tracts_pa.gpkg` represent each tract. Hospital coordinates, status, facility type, and county FIPS come from `hospitals.csv`. Distances are calculated after projecting both coordinate sets to NAD83 / Conus Albers (EPSG:5070), in meters, then converted to miles (1 mile = 1,609.344 m). Radius counts include open general acute-care inventory locations at or within the specified straight-line radius. Facilities outside Centre County are included in the proximity calculation, so nearby cross-county hospitals can contribute.

The CSV also includes distance and type for the closest **OPEN record of any type** in the inventory, for context only. A psychiatric or rehabilitation facility is not necessarily a substitute for acute hospital care; use the acute-care distance as the primary indicator. Hospital IDs, nearest facility details, and tract GEOIDs are retained for traceability.

## Limitations

These are point-to-point Euclidean distances in a projected coordinate system, **not road-network distance, travel time, or service availability**. An internal point does not represent where residents live within a tract; the measure is not population-weighted and does not account for capacity, eligibility, specialty services, or barriers to access. Results are conditional on the supplied inventory and its status/type classifications and may omit or misclassify facilities. The county total counts records assigned to Centre County by inventory FIPS; it should not be interpreted as an independently verified census of operating hospitals.
'''
open(W+'/method_note.md','w').write(note)
# Validate artifact names, schema, uniqueness, count and numeric values.
import pandas as pd
prox=pd.read_csv(W+'/tract_proximity.csv'); ctx=pd.read_csv(W+'/county_context.csv')
print('files',[(x,os.path.getsize(W+'/'+x)) for x in ['tract_proximity.csv','county_context.csv','method_note.md']])
print('shape',prox.shape,ctx.shape,'unique ids',prox.tract_geoid.nunique(),'missing',prox.isna().sum().to_dict())
print('mi range',prox.nearest_open_general_acute_distance_mi.min(),prox.nearest_open_general_acute_distance_mi.max(),'negative counts?',(prox[['open_general_acute_hospitals_within_10mi','open_general_acute_hospitals_within_25mi']]<0).any().any())
print('county row',ctx.to_dict(orient='records'))