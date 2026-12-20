import os
w=os.environ['AGENT_WORKSPACE']
note='''# Arizona county hospital capacity report — decision note

## Decision and measure
Use the county rows in `results.csv` to report the number of source records marked `OPEN`, the number of those with known versus missing bed counts, the sum of recorded beds, and recorded known beds per 1,000 residents. The denominator is the supplied 2024 county population. The final `STATEWIDE` row is a reconciliation row, not another county.

## Statewide accounting
The Arizona subset contains 144 facility records: 135 marked OPEN and 9 marked CLOSED. Among OPEN records, 101 have a recorded bed value and 34 have no bed value. The known OPEN-bed total is 15,307. Summed 2024 population is 7,582,384, yielding 2.019 recorded known beds per 1,000 residents. County sums reconcile to all of these totals. All 15 Arizona counties in the population file are represented; Greenlee has zero matching facility records in this input.

## Interpretation and limitations
Missing bed values are counted as unknown—not zero or imputed. The rate is therefore a known-capacity reporting rate and can understate actual capacity where records are missing. “Beds” are source-recorded capacity, not verified staffed, available, or service-specific beds. OPEN is the supplied status field, not an independently verified current operating status. County rates are ecological summaries and do not measure individual access or travel time. The source files provide no explicit hospital-record vintage, so the report should not be treated as a current operational inventory without source-date verification.

## Reproduction
Run `python analysis.py` with `AGENT_DATA_DIR` set to the input directory and `AGENT_WORKSPACE` set to the output directory, or pass `--input-dir` and `--output`. The script validates identifiers, statuses, bed values, joins, and statewide/count reconciliation before export.
'''
open(w+'/decision_note.md','w').write(note)
print('words',len(note.split()))