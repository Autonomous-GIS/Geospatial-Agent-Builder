import os, pathlib
out=pathlib.Path(os.environ['AGENT_WORKSPACE'])
text='''# County hospital bed-rate comparison — methods

## Indicator and scope

The comparison uses **recorded beds per 1,000 residents** for each Arizona county:

\[
\text{recorded beds per 1,000}_c = \frac{\text{sum of non-missing bed counts at included facilities in county }c}{\text{2024 county population}_c} \times 1{,}000.
\]

This is a county-level, location-based supply rate. It compares the beds recorded at facilities located in a county with that county's population; it is not a measure of travel access, resident use, staffing, occupancy, or clinical capacity available at a particular time.

## Inputs and processing

- `hospitals.csv`: selected records with `state == AZ` and `status == OPEN`. Facility county assignments use its full `county_fips` code. All facility `type` categories in the supplied data are included; no service-type filter was applied. Each facility record is counted once (hospital IDs are unique in the input).
- `county_population.csv`: Arizona rows (`state_fips == 4`, `state_name == Arizona`); `GEOID` is used as the full county FIPS identifier and `population_2024` as the denominator.
- The numerator sums non-missing `beds` values. Missing bed counts are not imputed as zero at facility level. Closed facilities are excluded. The county table separately reports the number of open facility records with and without reported beds, so incompleteness is visible.
- All 15 Arizona population records are retained, including counties with no qualifying open facility records. For such a county the recorded-bed sum and resulting rate are zero; this means no open-facility bed capacity was recorded in the supplied facilities file for that county, not that residents have no hospital access.
- Rates are rounded to three decimal places in the CSV. Rank is descending by the unrounded rate; no ties occur.

## Findings

Pima County has the highest observed rate (2.923 recorded beds per 1,000 residents), followed by Mohave (2.596) and Coconino (2.122). Pinal is lowest among counties with open facility records (0.485); Greenlee has a recorded rate of zero because it has no open facility records in this input. The statewide pooled rate, computed as total observed Arizona facility beds divided by the total Arizona population, is about **2.019 per 1,000**. It is a population-weighted benchmark, not the arithmetic mean of county rates.

## Data checks and limitations

- The supplied population file has 15 Arizona county records; all 15 are included in the output. Population totals 7,582,384.
- The facilities file has 144 Arizona records: 135 marked OPEN and 9 CLOSED. Among the 135 open records, 101 have reported bed counts and 34 have missing bed counts. The included observed bed sum is 15,307. Missing counts can cause a county's observed numerator and rate to understate capacity; rates with missing-bed facility records should be interpreted cautiously.
- Facility bed-count reference date/period and bed definition are not stated in the supplied files. Accordingly, these are recorded bed counts, not necessarily staffed or operational beds, and are not guaranteed to be temporally aligned with 2024 population.
- This calculation assigns supply to the facility's recorded county and does not model cross-county care flows, facilities outside Arizona, travel times, population distribution within counties, or demand differences. County rates should not be interpreted as geographic accessibility or as a prediction of outcomes.

## Output

`county_bed_rates.csv` contains county FIPS, county name, 2024 population, qualifying open-facility counts (including counts with missing bed values), recorded bed total, beds per 1,000, and descending rate rank.
'''
(out/'methods.md').write_text(text)
# Re-open and sanity check outputs
import pandas as pd
rates=pd.read_csv(out/'county_bed_rates.csv')
print('artifacts',[(x.name,x.stat().st_size) for x in [out/'county_bed_rates.csv',out/'methods.md']])
print('rows',len(rates),'unique counties',rates.county_fips.nunique(),'rate range',rates.beds_per_1000.min(),rates.beds_per_1000.max(),'missing rates',rates.beds_per_1000.isna().sum())
print('rate sum check',round((rates.recorded_beds.sum()/rates.population_2024.sum()*1000),6),'bed total',rates.recorded_beds.sum(),'open facility counts',rates.open_facility_records.sum())