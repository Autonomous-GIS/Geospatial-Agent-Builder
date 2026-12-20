import os
p=os.environ['AGENT_WORKSPACE']
text='''# Arizona county hospital-bed rates — validation and interpretation

## Result

The county accounts are **not additive into a valid statewide total**. The 20 km rule is a proximity account around every Arizona county boundary, not a mutually exclusive assignment of hospitals to counties. A hospital can be assigned to several counties, while hospitals farther than the threshold from every county boundary are absent. Consequently, summing county bed numerators (or population-weighting the resulting county rates) neither counts each facility once nor covers all Arizona open facilities.

## Method

- Read the provided `hospitals.csv`, `counties.geojson`, and `county_population.csv`; retained the 15 Arizona counties (FIPS 04001–04027) and their 2024 population denominators. The Arizona population sum is 7,582,384.
- Retained hospital rows with `state == AZ` and recorded `status == OPEN` (case-insensitive): 135 records. Used the point coordinates and measured shortest planar distance to each county polygon's **boundary** after projecting the data from longitude/latitude (WGS84) to EPSG:26949 (Arizona Central, meters). A facility qualifies for a county account when distance is <= the stated threshold. This is literal distance-to-boundary, not point-in-county or distance to the county polygon interior.
- For each county and threshold, reported the qualifying facility count, bed-reporting and bed-missing facility counts, sum of reported beds, and reported beds per 1,000 county residents. Null bed values were not treated as zero; rates are based on reported bed counts only. Facility ID lists are included in the county CSV to make overlapping assignments auditable.
- Used 20 km as the requested primary distance and 10 km as a narrower sensitivity case. `statewide_reconciliation.csv` also provides an all-Arizona-open-facilities reference, without the boundary-distance filter.

## Reconciliation (why county rates do not form a statewide total)

At **20 km**, there are 95 county-facility assignments but only 51 distinct open facilities in their union: 44 assignments are duplicates. The county accounts sum to 6,110 reported beds, while deduplicating the union yields 3,483; the difference (2,627 beds) is repeated accounting, not additional capacity. Another 84 of the 135 Arizona OPEN records are outside every county's 20 km boundary band. Thirteen of the 51 in-band records have no bed value.

At **10 km**, the corresponding figures are 51 assignments, 31 distinct facilities, 20 duplicate assignments, and 104 open records outside all county bands. The county-account bed sum is 3,524 versus 2,220 beds after de-duplication; nine in-band facilities lack bed data.

Thus the denominator (sum of county populations) is a valid statewide population denominator, but the county numerators do not partition statewide beds. The sum-of-accounts figures per 1,000 statewide population in the reconciliation CSV (0.806 at 20 km; 0.465 at 10 km) are diagnostics only—not statewide rates. Deduplicating only the boundary-band union is also incomplete and is not a substitute for a complete statewide facility inventory.

As a separate statewide inventory reference, all 135 Arizona OPEN records sum to **15,307 reported beds**, or **2.019 reported beds per 1,000 population**. This is a recorded-bed rate, not a complete capacity estimate: **34 OPEN records have missing bed counts**. It is not derived by aggregating the county boundary accounts.

## Distance sensitivity

Increasing the boundary distance from 10 km to 20 km raises the number of county assignments from 51 to 95 (+86%) and the account bed sum from 3,524 to 6,110 (+73%). The apparent county rates are materially sensitive: for example, Pinal rises from 2.357 to 4.388 beds per 1,000; Maricopa from 0.203 to 0.421; and Apache from 0 recorded beds at 10 km to 1.620 at 20 km. Zero rates indicate no *reported* beds in the selected account, not necessarily absence of hospital capacity. The comparison supports treating these as threshold-dependent proximity indicators rather than county-owned supply rates.

## Files and checks

- `county_service_accounts.csv`: 15 county rows; contains both 20 km and 10 km accounts, population denominators, known-bed rates, missing-bed counts, and matching facility IDs.
- `statewide_reconciliation.csv`: 10 km and 20 km reconciliation rows plus the all-Arizona-OPEN reference row; includes assignment duplication, unassigned-to-any-band facilities, reported-bed totals, and rates.

Counts are based on the supplied records and are not externally verified. The point-to-boundary operation is planar in the stated projected CRS; no network travel time, facility capacity validation, or allocation of a shared facility's beds among counties was performed. If “within 20 km of a county boundary” was intended to mean within 20 km of the county polygon (including its interior), that is a different spatial rule and will produce different accounts.
'''
open(p+'/validation.md','w').write(text)
# quick validation
import pandas as pd
c=pd.read_csv(p+'/county_service_accounts.csv');r=pd.read_csv(p+'/statewide_reconciliation.csv')
print('county rows',len(c),'unique fips',c.county_fips.nunique(),'reconciliation rows',len(r));print('output files',[(x,os.path.getsize(p+'/'+x)) for x in ['county_service_accounts.csv','statewide_reconciliation.csv','validation.md']]);
print(c[['county_fips','open_facilities_20km','known_beds_20km','open_facilities_10km','known_beds_10km']].tail(2).to_string(index=False))