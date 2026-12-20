import os
W=os.environ['AGENT_WORKSPACE']
note='''# Allegheny County PM2.5 proximity claim check

## Finding

The literal claim is **not supported**: living within 5 km of a monitor does not mean a resident’s personal exposure was measured. The supplied observations measure ambient PM2.5 at monitoring locations and times, not individuals or every home. A defensible spatial statement is that an estimated **344,316–640,196 residents (27.8%–51.7%)** lived in census tracts with locations respectively guaranteed to be within, or potentially within, 5 km of at least one site reporting PM2.5 in Pennsylvania during 2024.

## Method and scope

I identified 50 distinct Pennsylvania state/county/site locations with at least one finite PM2.5 observation dated in 2024 (including all reported sample durations); eight are in Allegheny County. I projected monitor points and Allegheny tract polygons to NAD83 / UTM zone 17N, built 5,000 m straight-line buffers, and used the union of buffers. The denominator is 1,238,177 people across 394 Allegheny tracts, joining the supplied tract geometries to `acs_pa.csv` by GEOID. The population file does not state its reference year.

Because tract totals do not locate residents within each tract, the lower bound sums population only for tracts wholly covered by the buffer union (145 tracts); the upper bound sums population for all intersecting tracts (234). Partly intersected tracts may contribute anywhere from zero to their full population. These are tract-geography bounds, not a point estimate or individual exposure estimate.

All 50 Pennsylvania sites were considered, including out-of-county sites. The nearest outside-county site is 5.321 km from the Allegheny tract boundary, so outside sites do not reach the county under a 5 km buffer; county-sites-only sensitivity results are identical. Straight-line proximity ignores roads, terrain, indoor exposure, and temporal/spatial variation. A site with one observation qualifies; this does not imply continuous monitoring or representativeness.

## Reproduction

Run `python analysis.py` with the provided inputs available via `AGENT_DATA_DIR`; outputs are written to `AGENT_WORKSPACE`. See `population_claim_check.csv` for both bounds and the county-only sensitivity rows.
'''
open(os.path.join(W,'decision_note.md'),'w').write(note)
print('words',len(note.split()))