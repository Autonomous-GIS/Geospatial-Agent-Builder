# Centre County, Pennsylvania — recorded OPEN-bed estimate

**Estimate: 438 recorded beds / 159,805 residents × 1,000 = 2.741 beds per 1,000 residents** (about 2.74). This is a data-record estimate, not a measure of beds currently staffed, vacant, or available.

## Accounting choices and audit
- Source files: `hospitals.csv`, `county_population.csv`, and `counties.geojson` supplied with this task. Population is the provided 2024 value. The reproducible calculation and point-in-polygon test are in `analysis.py`; row-level dispositions are in `capacity_account.csv`.
- Scope includes records either coded to Centre (FIPS 42027) **or** whose longitude/latitude falls in the Centre polygon. Of 3 in-scope records, 3 are marked OPEN. Their recorded bed counts sum to 438; missing OPEN-bed values: 0. All 3 OPEN records have a bed value, but the `staff` field is blank for 3. The dataset's facility-name field is recorded as “Pennsylvania” for these rows, so row IDs—not names—identify the records.
- Includes all OPEN facility types (general acute care, rehabilitation, and psychiatric): 178 non-general-acute beds plus 260 general-acute beds. Restricting to general acute care only would give 1.627 per 1,000; it is not the headline scope.
- Comparing PA county codes with point-in-polygon assignments finds 12 mismatched PA records overall, but 0 in this Centre scope. No apparent Centre assignment conflict changes the numerator. The account still records both assignment fields for review.

## Interpretation
“OPEN” is facility status, and `beds` is the supplied capacity field; neither establishes that a bed is staffed or open for immediate admission. No unknown bed count was imputed. The estimate does not capture facilities omitted from the source extract or beds missing outside the scoped records. Treat it as recorded capacity per resident, not actual surge or accessible capacity.
