import os
out=os.environ['AGENT_WORKSPACE']
note='''# Decision note: Washington county road maps

**Verdict.** Total mapped road length is a valid description of county road stock, but not a fair stand-alone comparison of road provision. It favors populous counties and can make small totals look like poor service, while ignoring population served and the land area/settlement pattern roads cover. The `original_map.png` retains that raw indicator; `revised_map.png` compares the same mapped line-length stock per 1,000 residents (2024), with county quintiles on both maps.

**What changes.** King has the most mapped road length (24,386 km; rank 1 of 39) yet the least per resident (10.4 km/1,000; rank 39). Pierce shifts from raw rank 4 to per-capita rank 37; Clark and Snohomish are also in the six lowest per-capita counties. These are screening flags for comparatively less mapped road stock per resident—not findings that those counties are underserved. Conversely, Wahkiakum is last by total length but ranks 10th per resident; San Juan moves from raw rank 38 to per-capita rank 23. Very high rural ratios (Ferry 1,309 km/1,000) reflect small populations and may imply long, sparse networks rather than good access. `map_data.csv` also reports road km per land km²: use it to see geographic sparsity, not as a substitute service standard.

**Caveats.** I summed all 374,761 supplied road features, projected from EPSG:4326 to EPSG:32610, and joined by county GEOID; populations are 2024, but road vintage is undocumented. Exact duplicate line geometries within a county add 12,236 km (4.4% statewide; up to 1,056 km in Chelan). I retain them to preserve the supplied feature-sum indicator rather than assume every overlap is erroneous; the CSV includes an exact-geometry-deduplicated sensitivity. Deduplication shifts raw ranks by at most four places. Road class/completeness, network connectivity, quality, capacity, travel demand, access and cross-county use are not measured. Assessing actual service gaps needs those measures and local thresholds; neither map alone establishes underserved areas.
'''
open(os.path.join(out,'decision_note.md'),'w').write(note)
print('words',len(note.split()))
