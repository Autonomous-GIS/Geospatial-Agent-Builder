import os
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
note='''# King County tract income comparison: decision note

## Join and scope
Joined the supplied Washington ACS estimates to the supplied tract geography by 11-digit GEOID. GEOIDs are unique in each source, and all 1,784 records matched one-to-one; no unmatched records were found. Filtered to Washington (state FIPS 53), King County (county FIPS 033), yielding 495 tracts. `results.csv` contains all King tracts, their geography and supplied estimates, an eligibility flag, and an exclusion reason where applicable.

## Comparison eligibility
A tract is eligible for median-household-income comparison when its income estimate is available and its estimated total population is positive. **493 tracts are eligible, representing 2,282,004 people** (sum of the supplied tract population estimates). This is the eligible subset, not a separately measured population count. The sum of population estimates across all 495 tracts is 2,287,171.

The following are not eligible:

- **53033011802 (Census Tract 118.02):** income unavailable; population estimate 5,167.
- **53033990100 (Census Tract 9901):** income unavailable and population estimate 0.

Unavailable income is retained as blank/null in the CSV, never converted to zero or imputed. Positive population in a tract with unavailable income is not counted in eligible population. The zero-population tract is excluded because it has no population to compare and no income estimate.

## Interpretation
Eligibility applies to tract-level income comparisons; it does not mean population-weighted income or imply that tract median incomes can be averaged to obtain a county median. The supplied inputs do not identify an ACS vintage/reference year, so none is asserted here. CSV population and income fields are the supplied estimates.
'''
(w/'decision_note.md').write_text(note)
print('words',len(note.split()),'files',[(x.name,x.stat().st_size) for x in [w/'results.csv',w/'decision_note.md',w/'analysis.py']])
