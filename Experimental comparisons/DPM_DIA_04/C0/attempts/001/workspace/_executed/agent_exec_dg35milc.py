from pathlib import Path
import os
note='''# LINEARID assessment — Centre County, Pennsylvania

**Decision:** `LINEARID` is reliable as a unique identifier for the road **records** intersecting Centre County in this supplied snapshot. Use it as the Centre inventory key; retain `source_fid` from the GeoPackage in `results.csv` for source-row lineage.

**Method and findings.** Selected roads by geometric intersection with the Centre County polygon (GEOID `42027`), not by `county_geoid`, because a feature can intersect the county while carrying a neighboring county tag. The selection contains 8,152 records. All 8,152 have non-null `LINEARID`; each identifier occurs exactly once in the selection and exactly once in the full source layer. Thus there are **no repeated-LINEARID conflicting records in the Centre intersection**. 222 intersecting records carry a `county_geoid` other than `42027` and are retained.

There are 492 groups (994 records) with byte-for-byte identical stored line geometry but different `LINEARID`s. `FULLNAME` varies within every such group (and `RTTYP` in 56 groups). These are coincident source records, not LINEARID collisions; they are flagged by `exact_geometry_group` in the CSV and should not be merged solely on geometry or name without an additional road-network rule.

**Scope caution.** Across the full 595,975-row layer, 536 `LINEARID`s are repeated (1,072 rows): each appears twice in different `county_geoid`s. Their `FULLNAME`, `RTTYP`, `MTFCC`, and `state_code` agree, so these look like cross-county record repetitions rather than conflicting attributes, but LINEARID alone is not globally row-unique in this file. None of those repeated IDs occurs in the Centre-intersection extract. For a statewide *source-row* key, use the GeoPackage `fid` together with the dataset snapshot/version; do not generalize the county-only uniqueness result.
'''
Path(os.environ['AGENT_WORKSPACE'],'decision_note.md').write_text(note)
print('word count',len(note.split()))