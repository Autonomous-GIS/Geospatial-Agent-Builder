import os
ws=os.environ['AGENT_WORKSPACE']
note='''# Decision note: Washington county road provision

## Decision
A total-road-length map is useful as an inventory summary, but is not a fair stand-alone comparison of road provision. More populated counties need more network to serve residents, while county area and settlement pattern also strongly shape mileage. The unadjusted map therefore makes scale look like adequacy: King has the most mapped road (15,153 mi) but the fewest miles per 1,000 residents (6.47). Conversely, a small rural county can have little total mileage but many miles per resident.

## Revised view and change in apparent need
The revised map shows mapped miles per 1,000 residents using the supplied 2024 county population, grouped into equal-count quintiles (eight counties each). Compared with the original map's lowest-mileage quintile—Wahkiakum, San Juan, Garfield, Asotin, Columbia, Island, Jefferson and Franklin—the revised lowest-rate quintile is King, Clark, Pierce, Snohomish, Kitsap, Thurston, Spokane and Whatcom. Thus populous counties that looked well supplied by total miles, especially King, Clark, Pierce and Snohomish, move toward the low end when network is scaled to residents. Small-county low totals no longer automatically imply low per-resident inventory. These are shifts in relative *mapped-miles-per-resident*, not findings that those counties are underserved.

## Caveats / use
Per-capita length is a transparent demand-scaled inventory proxy, not a service-quality or access measure. It does not account for road condition, capacity, functional class, traffic, commuting, visitors, topography, settlement dispersion, or whether roads are reachable. It can make sparse/rural networks look ample because fewer people share them. Land-area density (also included in `map_data.csv`) addresses spatial extent differently, but can unfairly penalize rugged or sparsely settled counties. Use both indicators as screening context; determine actual underserved areas with local access, condition, safety, and demand evidence. Lengths are summed from the supplied road features by their county GEOID in EPSG:32610; the mapped inventory's completeness and feature definitions are assumed, not independently verified. The quintiles are relative to these 39 counties and conceal within-class magnitude differences.
'''
open(ws+'/decision_note.md','w').write(note)
import re
print('word count',len(re.findall(r"\b[\w’'-]+\b",note)))
