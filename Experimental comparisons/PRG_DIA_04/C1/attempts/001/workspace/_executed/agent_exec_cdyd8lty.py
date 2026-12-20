import os
W=os.environ['AGENT_WORKSPACE']
note='''# Decision note: Centre County tract–hospital proximity

**Result.** Using Census tract internal points, 29 of 41 Centre County tracts have at least one recorded OPEN hospital within 10 km. These 37 tract–hospital links involve 3 distinct facilities; 6 tracts link to multiple facilities, and 12 tracts have no qualifying facility. The covered tracts contain an estimated 115,416 people (out of 158,576 across all 41 tracts).

**Population grain matters.** Summing population once per covered tract gives 115,416. Summing population on every tract–hospital relationship gives 156,223, an excess of 40,807 people (35.4% above the covered-tract total). This is duplicate counting—not additional or uniquely served population—because population is repeated for each facility link. Use the tract-level total for unique population in covered tracts; use the relationship-level measure only when intentionally weighting population by facility relationships. Uncovered tracts are excluded from both compared covered-population totals.

**Method and limits.** The analysis joins the supplied ACS population estimates to Centre County (FIPS 42027) tract GEOIDs and measures straight-line point-to-point distances from Census internal points to all valid-coordinate hospital records whose status is OPEN (case-normalized). Distances are calculated in UTM zone 18N (EPSG:32618); the inclusive threshold is 10,000 m. This is proximity, not drive time, service capacity, or proof of actual access. The hospital file's recorded names are generic (“Pennsylvania”); facility IDs and types are included to distinguish the three facilities. `results.csv` is long-form: one row per link plus one placeholder row for each unmatched tract; tract population and facility count repeat on link rows. `relationship_population_est` is the per-link population contribution (zero for unmatched placeholders).
'''
open(os.path.join(W,'decision_note.md'),'w').write(note)
print('words',len(note.split()))