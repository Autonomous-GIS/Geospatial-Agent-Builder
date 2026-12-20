import os
w=os.environ['AGENT_WORKSPACE']
note='''# Arizona county hospital capacity — decision note

## Finding
The input records **135 OPEN hospitals** across Arizona’s 15 counties. Of these, 101 have a recorded bed count totaling **15,307 known beds**; bed capacity is unreported for 34 OPEN records. Against the supplied 2024 county-population total of **7,582,384**, that is **2.0188 known beds per 1,000 residents**. This is a known-capacity rate, not a complete bed-supply or access measure: missing bed counts are unknown, not zero.

## Auditable statewide accounting
The Arizona hospital extract has 144 records: **135 OPEN + 9 CLOSED = 144**. Among OPEN records, **101 with known beds + 34 with unknown beds = 135**. The 15 county rows reconcile to the statewide row for records, statuses, known/unknown bed-reporting counts, population, and known beds. County FIPS are joined using the population file’s full GEOID. Counties without OPEN records remain in the report.

## Definitions and limitations
“Recorded OPEN hospital” means an Arizona row whose `status` is OPEN; facility types are not filtered. Known capacity is the sum of nonmissing `beds` values on those OPEN rows. “Unknown” counts OPEN records with missing `beds`; no numeric estimate is imputed. Rate = known beds ÷ 2024 population × 1,000, rounded to four decimals. The source fields do not establish staffed, available, or operational beds, nor population-to-facility catchments. Treat comparisons as descriptive of these recorded inputs only.

## Reproduction
`analysis.py` reads `hospitals.csv` and `county_population.csv` from `AGENT_DATA_DIR` (or `--data-dir`) and writes `results.csv` into `AGENT_WORKSPACE` (or `--output-dir`). It validates AZ status, IDs, county linkage, and additive statewide reconciliations. Inputs are not changed. `counties.geojson` is not needed for this tabular county aggregation.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
print('words',len(note.split()))