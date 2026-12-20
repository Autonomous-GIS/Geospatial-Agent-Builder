from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE'])
note='''# King County tract income comparison — decision note

**Decision:** Use `results.csv` as the tract-level comparison input, with `comparison_eligible == True` selecting eligible records. Eligibility means the supplied median-household-income estimate is nonblank and the supplied total-population estimate is greater than zero. It is a screening rule, not a claim that every resident is in the income measure’s universe.

**Coverage and eligible population:** The geography and ACS files contain the same 495 unique King County tract GEOIDs and join one-to-one; no tract is lost or unmatched. Of these, **493 tracts** are eligible, representing **2,282,004** summed population estimate across those tracts. This is the population estimate in eligible tracts, not a household count or an income-universe denominator. The CSV retains the supplied geography, ACS values, eligibility flag, and status for every tract.

**Unavailable values/exclusions:** Blank median income is kept missing (not changed to zero). Tract **53033011802** (Census Tract 118.02) has population estimate **5,167** but no income estimate, so it is excluded. Tract **53033990100** (Census Tract 9901) has no income estimate and population estimate **0**, so it is also excluded; it adds no population to the eligible total. These are the only two missing income values in King County.

**Caveats:** The supplied files do not identify the ACS release/reference period, estimate annotations, or margins of error. Comparisons are therefore provisional: confirm matching vintage and review ACS uncertainty/product documentation before substantive inference. This join and completeness check do not establish estimate accuracy or statistical significance.
'''
(w/'decision_note.md').write_text(note)
print('word count',len(note.split())); print([p.name for p in [w/'results.csv',w/'decision_note.md',w/'analysis.py']]);
