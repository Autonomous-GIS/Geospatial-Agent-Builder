import os
ws=os.environ['AGENT_WORKSPACE']
note='''# Miami-Dade boundary decision

Compared the supplied county polygon (GEOID 12086) with the union of 707 Florida tracts for county 086, in equal-area EPSG:5070. All tract geometries are valid.

The county polygon is 5,217.46 km² and tract union 6,188.31 km². They overlap by 5,183.01 km²: tracts cover 99.34% of the supplied county, while only 83.75% of the tract-union area lies inside it. The county-only sliver is 34.45 km² (0.66% of county area); tract-only area is 1,005.30 km². Total symmetric difference is 1,039.75 km² (19.93% of county area), so using the unfiltered tract union as a county outline would materially overstate the footprint.

A single zero-land-area tract, GEOID 12086990000 (ALAND=0), accounts for 820.00 km² outside the county—81.6% of all tract-only area. The remaining 185.30 km² outside comes from land-bearing tract geometries (which can also contain water). These inputs do not identify the source vintage or establish the precise cause of residual edge differences; coastal/water delineation is a plausible contributor, not a confirmed explanation.

**Recommendation:** Use the supplied county polygon as the county-wide area of interest for future county analysis. Keep original tract polygons and attributes intact for tract-level joins; do not use their raw union as the county boundary. Exclude the zero-land-area tract for land/population analyses. For area-based calculations, intersect geometries with the county polygon; for tract counts or totals, use an explicit assignment rule rather than clipping and summing, to avoid changing tract attributes or double counting. If the intended subject is Census tract coverage including offshore water, use and label that as a distinct footprint instead.
'''
open(os.path.join(ws,'decision_note.md'),'w').write(note)
print('words',len(note.split()))