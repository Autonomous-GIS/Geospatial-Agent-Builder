import os
w=os.environ['AGENT_WORKSPACE']
note='''# Decision note: Centre County tract association

The 40 tracts with a defined poverty rate show a positive, moderate rank association between estimated poverty rate and developed-land share (Spearman ρ = 0.509, n = 40; unadjusted two-sided p = 0.00079). Tracts ranking higher in poverty estimates tended also to rank higher in developed share. This is a cross-sectional, tract-level association—not evidence of a causal effect or an individual-level relationship.

**Coverage and construction.** The county contains 41 tracts in the boundary file; all 41 matched an ACS table record and had raster coverage. One tract (GEOID 42027011202) had a zero poverty-universe denominator (0 below poverty / 0 universe), so its poverty rate is undefined and it is excluded from the correlation. The 40 complete cases therefore represent 40/41 (97.6%) of county tracts. Raster coverage, approximated from 30 m pixel-center inclusion and valid-pixel area divided by projected tract area, ranged from 99.39% to 100.25% (median 100.00%); slight values over 100% reflect raster boundary/pixelization effects. Developed share is the proportion of valid included pixels coded 21–24, assumed to be developed classes, not population-weighted exposure.

The analysis uses unadjusted Spearman correlation, which captures monotonic rank association but does not control confounding or spatial dependence. Tract-level aggregation risks ecological inference and results can depend on geography (MAUP). Input files did not provide an explicit reference year or class legend; verify these definitions and temporal alignment before policy use. See `analysis.py` for reproducible processing and `tract_results.csv` for all 41 tracts, including the undefined rate and coverage fields.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
print('words',len(note.split()))