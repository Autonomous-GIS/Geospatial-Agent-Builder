import os
W=os.environ['AGENT_WORKSPACE']
note='''# Mapping decisions and limitations

- **Geography and join:** Selected Centre County, PA (state FIPS 42, county FIPS 027) from the supplied Pennsylvania census-tract geography and joined the supplied ACS table by 11-digit GEOID (one-to-one). The map and CSV contain 41 county tracts.
- **Poverty measure:** Calculated percent below poverty as `below_poverty_est / poverty_universe_est × 100`. Used fixed, interpretable bins: ≤5%, >5–10%, >10–15%, >15–25%, and >25%. One tract has a zero poverty universe, so its rate is undefined and is shown as no data (not zero). Estimates in very small universes (including 20 and 55 people in two tracts) can be unstable; rates are descriptive estimates, not precise counts of need.
- **Hospitals and neighborhoods:** Used all Pennsylvania hospital-register records with status exactly `OPEN`, regardless of facility type. Projected to NAD83 / UTM zone 18N and made 5,000 m straight-line buffers around point coordinates. Searched the full PA register for sites within 5 km of the county boundary, so an outside-county site would be included if its neighborhood reached the county. Three relevant OPEN records were found, all inside Centre County; no out-of-county site was within 5 km. The map shows their full buffers, and `map_data.csv` reports tract intersection, the share of each tract polygon area inside the union of buffers, number/IDs of intersecting neighborhoods, and distance from the tract centroid to its nearest listed OPEN facility.
- **Interpretation:** Buffers represent geometric proximity, not road travel time, accessibility, capacity, accepted patients, or current verified operating status. Hospital status and ACS vintage are only as supplied and are not dated in the inputs. Tract-area coverage uses total polygon area (including any water), not population-weighted coverage. Spatial overlap does not imply that poverty causes or predicts hospital access.

`analysis.py` reproduces the map and tract CSV from the read-only input files.
'''
p=os.path.join(W,'decision_note.md');open(p,'w').write(note)
print('words',len(note.split()))
for f in ['map.png','map_data.csv','decision_note.md','analysis.py']:
 p=os.path.join(W,f); print(f,os.path.getsize(p))