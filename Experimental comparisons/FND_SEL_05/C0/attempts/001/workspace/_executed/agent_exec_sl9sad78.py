import os
w=os.environ['AGENT_WORKSPACE']
note='''# King County hospital-capacity screen

## Recommendation
Use **recorded known beds within 10 km per 10,000 tract residents** as the primary screening indicator, and review the lowest-ranked tracts first (`capacity_indicator_rank_lowest_first`; ties share a rank). It more directly distinguishes potential capacity than either nearest-hospital distance or facility count. This is a screening proxy—not a measure of actual access, adequacy, or available staffed beds.

## Comparison and findings
The analysis covers all 495 King County census tracts and 124 recorded OPEN Washington facilities (including nearby facilities outside King County). Distance is straight-line from each tract's interior representative point in a local projected CRS. A 10 km radius is a transparent, fixed screening choice, not a travel-time or clinical catchment.

- **Nearest OPEN facility distance** identifies geographic remoteness, but cannot distinguish small from large hospitals.
- **OPEN facility count within 10 km** adds local context but weights every facility equally.
- **Known beds per 10,000 residents within 10 km** accounts for recorded scale and tract population; the CSV also supplies the raw count, bed sum, and bed-data coverage for interpretation.

Twenty-two tracts have no recorded OPEN facility within 10 km and score zero known beds; 24 more have nearby OPEN facilities but all those facilities lack a bed value, so their capacity indicator is blank rather than zero. One zero-population tract also has an undefined per-capita value. These unknowns should be investigated, not ranked as confirmed low capacity.

## Important limitations
All nearby facilities and available beds are summed, including unlike facility types; psychiatric, military, long-term-care, and specialty beds may not serve the same needs as general acute-care beds. Reported beds may not be staffed or available. A tract's entire population is used as denominator even though hospitals serve people outside the tract, and facilities within 10 km of the representative point are counted repeatedly for nearby tracts. Euclidean point distances ignore roads, barriers, transit, and within-tract variation (especially in large tracts). Thus low values are prompts for validation and local review, not definitive service gaps; blank values indicate missing data, not no capacity.

`analysis.py` reproduces `results.csv` from the read-only input files using `AGENT_DATA_DIR` and writes to `AGENT_WORKSPACE`.
'''
open(w+'/decision_note.md','w').write(note)
print('word count',len(note.split()),'written')