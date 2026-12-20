import os,pathlib
W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
text='''# Arizona county recorded-bed rates: methods and interpretation

## Measure

This is a **descriptive administrative inventory rate**, not a measure of staffed/available beds, adequacy, or actual access:

\[
\text{recorded beds per 1,000 residents}_c
=\frac{\text{sum of recorded beds for eligible facilities assigned to county }c}
{\text{county 2024 population}_c}\times 1{,}000.
\]

“Recorded beds” means the numeric `beds` field in the supplied facilities table. The source does not specify whether this means licensed, installed, staffed, occupied, or another bed concept. The rate should not be interpreted as actual operational capacity. The denominator is the supplied `population_2024` measure, in persons. Facility and population reference dates are not otherwise documented.

## Inputs and preparation

- `input/hospitals.csv`: facility identifiers, state/county fields, coordinates, beds, type, status, and source columns. Selected Arizona using `state == AZ`; facility identifiers were unique within the Arizona records.
- `input/county_population.csv`: selected Arizona using state FIPS 4 and Arizona state name; joined by five-character county GEOID/FIPS, not county name alone. The 15 county denominators are positive and sum to 7,582,384.
- `input/counties.geojson`: county polygons used for one-time facility-to-county attribution. Hospital longitude/latitude points were tested against Arizona county polygons in the supplied geometry. Each of the 144 Arizona facility points matched exactly one Arizona county polygon; none were unmatched or ambiguous. No distance or area calculations were made.

The numerator includes records with status exactly `OPEN`, across **all supplied facility types** (general acute care, psychiatric, critical access, long-term care, rehabilitation, special, military, and children’s facilities). `CLOSED` records were excluded. Open records with missing `beds` were retained in facility-count/quality fields but their unknown bed values were not imputed as zero or included in the bed sum. Negative and fractional Arizona bed values were not found.

## County attribution and data quality

County assignment uses the facility point’s location within the supplied county polygon, assigning each record once. Two Arizona records’ reported `county_fips` disagreed with their point-in-polygon county; both are flagged in `facility_county_code_mismatches` for the county to which the point was assigned. One record with 139 reported beds was assigned to Pinal by its coordinates although its table county is Pima; a second, with missing beds, was assigned to Graham although its table county is Gila. This choice prioritizes the supplied location and geometry for the area inventory; the disagreement indicates source/geocoding uncertainty, and using the table county instead would alter the two affected county results.

Of 135 `OPEN` records, 101 had a reported bed value and 34 had missing beds. The known-bed total is 15,307. Nine additional Arizona records were marked `CLOSED` and excluded. Missing values could mean incomplete reporting and may make county bed totals and rates undercounts. No adjustment was made for facility duplicates across campuses beyond confirming unique `hospital_id` values; the supplied records do not establish whether distinct IDs represent independent service capacity.

## Results summary

The highest rates are Pima (2.794 beds per 1,000), Mohave (2.596), and Coconino (2.122). The lowest nonzero rates are Apache (0.694), Pinal (0.755), and Santa Cruz (1.109). Greenlee has no `OPEN` facility record assigned in the supplied inventory, so its recorded-bed numerator and rate are zero; this is not evidence that residents have no reachable care. Arizona’s pooled rate from summed numerators and denominators is **2.019 recorded beds per 1,000 residents** (15,307 / 7,582,384 × 1,000), not the unweighted mean of county rates.

The CSV retains numerator, denominator, rate, rank, facility-record counts, missing-bed counts, excluded closed-record counts, and county-code mismatch flags. Rates are rounded to six decimals for output; ranks are based on unrounded calculated rates.

## Interpretation limits

These are county-boundary inventory rates. They assume only that supply located in a county is counted for that county; they do not model cross-county patient travel, catchments, referral patterns, competition, occupancy, staffing, specialty-specific need, service quality, or affordability. A county with few or no recorded local beds may have reachable facilities elsewhere. All supplied open facility types are combined, even though their beds may not be interchangeable for a particular care need. There is no provided source data dictionary, bed-status definition, operational snapshot date, or completeness guarantee, and the supplied population is from 2024. Consequently, use these rates for a bounded comparison of the supplied records only—not as a policy adequacy benchmark or a claim about actual capacity/access.

## Validation

- 15 unique Arizona county GEOIDs and a one-to-one population join; all county populations positive.
- County bed sums conserve all eligible known Arizona OPEN beds: 15,307 before and after assignment/aggregation.
- Facility counts reconcile: 135 OPEN = 101 with reported beds + 34 missing; 9 CLOSED excluded.
- All 144 Arizona points assigned once to an Arizona polygon; two county-code disagreements flagged.
- Selected county rates were independently recomputed; pooled rate uses summed beds divided by summed population.
'''
(W/'methods.md').write_text(text)
print('wrote',W/'methods.md')
print('--- csv first lines ---')
print((W/'county_bed_rates.csv').read_text().splitlines()[:4])
print('--- files ---')
for x in ['county_bed_rates.csv','methods.md','skill_task_state.json']:
 print(x,(W/x).stat().st_size)
