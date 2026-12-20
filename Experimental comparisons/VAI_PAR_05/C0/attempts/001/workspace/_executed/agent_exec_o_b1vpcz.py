import os
w=os.environ['AGENT_WORKSPACE']
note='''# Decision note: Florida recorded hospital beds per resident

## What was compared
Rates are summed recorded beds divided by 2024 county population, per 1,000 residents, for all Florida facility types in the hospital file. I compared four treatments: OPEN records only versus all records (including CLOSED), and missing beds contributing no known beds versus imputing each missing value with the Florida median for its recorded facility type. The medians used were 204 (general acute), 284 (children), and 222 (military) beds. All 7 missing counts are OPEN; the imputation adds 1,598 beds statewide. The file lists 342 OPEN and 7 CLOSED facilities, with 71,334 known OPEN beds and 754 known CLOSED beds.

## Sensitivity and interpretation
The five highest-rate counties are unchanged in all four scenarios (Baker, Gadsden, Union, Alachua, Columbia). Overall rank ordering is similar (pairwise Spearman correlations 0.983–0.995), but 30 of 67 counties change rank in at least one scenario; the largest within-county rank range is 23 places (Taylor). Most rate changes are localized to counties with missing-bed or CLOSED records. Eight counties have no facility listed and consequently a calculated recorded rate of zero in every scenario; that is not evidence that residents have no access to hospital care. Rates and ranks are descriptive, not a definitive adequacy or access measure.

## Limits
An unreported bed count is not zero; the median is a sensitivity assumption, not an observed count, and type medians mask facility size differences. Counting CLOSED facilities is a roster-based upper sensitivity, not current capacity. The inventory combines unlike facility types (including psychiatric, rehabilitation, long-term-care, military and other facilities); beds may not be interchangeable or staffed, open, or available to a given patient. The supplied files do not establish occupancy, service capability, quality, access restrictions, patient flows/referrals, or a common inventory reference date. County-of-facility rates do not measure residents' actual access, and county boundaries ignore care across county lines. Use rates to flag recorded geographic differences for follow-up—not to infer beds immediately available, care adequacy, or individual access.

## Files and method
`results.csv` contains county-level scenario bed totals, rates, ranks (1 = highest; ties use minimum rank), facility/missing counts, and the across-scenario rate/rank ranges. `analysis.py` reproduces it from the read-only inputs using the Florida type-specific medians.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
print(len(note.split()),len(note))