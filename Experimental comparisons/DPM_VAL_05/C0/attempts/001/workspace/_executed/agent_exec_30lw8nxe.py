import os
w=os.environ['AGENT_WORKSPACE']
note='''# Harris County tract validation decision

## Decision
The dataset is suitable for **cautious descriptive geographic comparison** of estimated poverty rates and median household income across the usable Harris County tracts. It is not complete coverage and does not support unqualified claims about every tract or statistical significance.

## Validation and coverage
The Texas ACS and tract layers each contain 6,896 unique Texas tract GEOIDs; there are no unmatched Texas records in either direction, and state+county+tract codes agree with ACS GEOIDs. Harris County (GEOID 48201) has 1,115 tract geometries and 1,115 ACS records, with no unmatched tract or ACS geography. The output GeoPackage retains all 1,115 geometries and explicitly flags unusable records rather than silently dropping them.

Thirteen tracts lack an estimated median household income. They represent 21,342 of 4,838,303 estimated residents (0.44%) and 121,520,291 of 4,421,854,725 m² of tract land (2.75%). The 1,102 usable tracts have both income and a valid poverty rate (below-poverty estimate divided by a positive poverty-universe estimate). They represent 4,816,961 residents (99.56%) and 4,300,334,434 m² (97.25%) of summed Harris tract land area. Poverty counts are internally consistent; five tracts have zero poverty universe, so a rate cannot be calculated there. No estimates were imputed.

## Limits
Population coverage is high enough for broad, population-centered descriptive comparisons, but the omitted geography is not zero and land coverage is lower. State conclusions as applying to the usable tracts/covered population, and avoid exhaustive countywide or place-specific claims. Tract median incomes cannot be averaged to produce a county median. The supplied data do not provide ACS vintage or margins of error, so uncertainty and statistical significance cannot be assessed. Land coverage uses Census ALAND summed across tracts.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
print('words',len(note.split()))