import os
W=os.environ['AGENT_WORKSPACE']
text='''# Methods: Arizona county recorded bed rates

## Inputs
- `hospitals.csv` — facility records, including state, county FIPS, status, type, and recorded bed count.
- `county_population.csv` — county population estimates (`population_2024`).
- `counties.geojson` was supplied but was not needed: the facility and population tables already provide county identifiers, so no spatial assignment was performed.

## Inclusion and aggregation
1. Selected facility records with `state == AZ` and `status == OPEN`. Closed facilities were excluded so the numerator reflects beds recorded for facilities listed as open. All listed facility types were retained; this is not limited to general acute-care hospitals.
2. Joined facility `county_fips` to Arizona population `GEOID` (the full state-plus-county FIPS code). Population records were restricted to `state_name == Arizona` and `state_fips == 4`. The population table's separate `county_fips` field contains only the county component; it was not used as the join key.
3. For each county, summed nonmissing `beds` from its included open facilities. Missing bed values were excluded from the sum, not imputed. The output reports open-facility counts, counts with reported beds, and counts with missing beds to make this limitation visible.
4. Calculated **beds per 1,000 population** as `recorded_beds / population_2024 * 1,000`. Counties are ordered by this rate descending; rank is based on the unrounded rate, while the CSV displays the rate to three decimal places. Rank uses competition ranking for exact ties.
5. Kept all 15 Arizona counties from the population table. A county with no matched open-facility record is represented as zero recorded facilities and zero recorded beds; this denotes no qualifying record in these inputs, not verified absence of beds.

## Results and interpretation
The input contains 135 Arizona facilities listed as open. Of those, 101 have a bed count and 34 have a missing bed count; the recorded counts sum to 15,307 beds. Pima County has the highest recorded rate (2.923 beds per 1,000 residents), followed by Mohave (2.596). Greenlee has no open facility record in the supplied facilities data and therefore has a recorded rate of 0.000. Among counties with at least one recorded bed, Pinal is lowest (0.485).

These are comparisons of *recorded* bed counts, not verified operational capacity or a measure of access, utilization, staffing, or quality. Missing counts may cause county totals and rates to understate capacity, and the all-types scope means facility beds need not be interchangeable across services. Population is the supplied 2024 estimate; no bed/population dates or source definitions beyond the supplied files were independently verified.
'''
with open(os.path.join(W,'methods.md'),'w') as f:f.write(text)
print('wrote',os.path.getsize(os.path.join(W,'methods.md')))
# final sanity checks
import pandas as pd
r=pd.read_csv(os.path.join(W,'county_bed_rates.csv'))
print(r.shape, r.columns.tolist(), 'unique FIPS',r.county_fips.nunique(), 'sum beds',r.recorded_beds.sum(), 'rank',r.rank_by_beds_per_1000.tolist())