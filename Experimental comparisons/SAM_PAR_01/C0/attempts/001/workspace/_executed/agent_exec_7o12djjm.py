import os
from pathlib import Path
out=Path(os.environ['AGENT_WORKSPACE'])
text='''# Miami-Dade tract-to-hospital proximity: methods and interpretation

## Deliverables
- `miami_access_sensitivity.csv` — one row for each of the 707 Miami-Dade County census tracts in the supplied tract layer.
- This note describes the data selection, distance calculation, sensitivity settings, and limitations.

## Inputs and geographic units
Used the read-only `tracts_fl.gpkg` and `hospitals.csv` in `AGENT_DATA_DIR`. Tracts were selected by 11-digit GEOID prefix `12086` (Florida state FIPS 12, Miami-Dade county FIPS 086). Distances originate at each tract's supplied Census internal point (`INTPTLAT`, `INTPTLON`), not the polygon centroid or a population-weighted location. Hospital records were limited to `county_fips=12086` and `status=OPEN`; the resulting set contains 37 unique hospital IDs with valid coordinates. The one non-open (CLOSED) county record was excluded. All listed open facility types were retained (including general acute care, psychiatric, rehabilitation, long-term care, specialty, children's, and military facilities), since the input does not establish a single service type appropriate to every use.

## Distance and sensitivity settings
For every tract point, calculated WGS84 ellipsoidal geodesic (great-circle) distances to all 37 included hospital coordinate points using `pyproj.Geod` (ellipsoid WGS84). The nearest facility is the minimum of these distances. Distances are reported in miles and kilometers (1 mile = 1.609344 km).

Two plausible straight-line distance-band settings are evaluated:
- **5 miles:** a more local proximity screen.
- **10 miles:** a broader proximity screen.

For each band, the CSV reports the number of included open hospital records within or exactly at the threshold and a Boolean flag (`within_5mi`, `within_10mi`) indicating whether at least one is within that band. The nearest-facility fields identify the minimum-distance record regardless of either cutoff. Bands are inclusive (`distance <= threshold`).

## Results at a glance
- **5-mile setting:** 690/707 tracts (97.6%) have at least one included record within 5 straight-line miles; 17 do not.
- **10-mile setting:** 704/707 tracts (99.6%) have at least one within 10 straight-line miles; 3 do not.
- Median nearest-record distance is 1.706 miles; the maximum is 16.654 miles.

These summaries describe tract internal points, not residents' individual locations. A higher threshold predictably increases measured coverage; neither percentage should be interpreted as the share of population served or as proof of access.

## Interpretation and limitations
This is a geographic proximity screening, not a travel-time or road-network analysis. Straight-line distance does not account for road layout, traffic, transit, bridges/water barriers, facility capacity, services offered, insurance, or patient eligibility. Facility types vary and are all counted equally; an included facility may not provide a particular type of care. Only hospitals recorded within Miami-Dade are considered, so nearby hospitals across county boundaries are omitted. Status, location, and facility records inherit the supplied data's accuracy and date limitations. Thus the 5- and 10-mile results are sensitivity scenarios—not validated clinical catchments or formal network service areas.

## CSV fields
`GEOID` and `tract_name` identify the tract; internal-point latitude/longitude state the origin; nearest hospital ID/name/type and distance fields describe the closest included record; `open_hospitals_within_5mi` / `open_hospitals_within_10mi` are record counts; `within_5mi` / `within_10mi` are threshold flags.
'''
(out/'methods.md').write_text(text)
print((out/'methods.md').stat().st_size, 'bytes')