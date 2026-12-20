import os,pathlib
p=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('assert tracts_m.GEOID.is_unique\nassert 0 <= 100*lower_pop/population_total <= 100*upper_pop/population_total <= 100\n', '''assert tracts_m.GEOID.is_unique
assert 0 <= 100*lower_pop/population_total <= 100*upper_pop/population_total <= 100
# Synthetic edge checks: a 5 km boundary point is included in the expanded
# upper catchment but not in the shrunken lower catchment; known metric pair.
test_origin = Point(0, 0)
test_boundary = Point(RADIUS_M, 0)
assert abs(test_origin.distance(Point(1000, 0)) - 1000) < 1e-9
assert test_boundary.distance(test_origin) == RADIUS_M
assert test_origin.buffer(RADIUS_M + SLACK_M, quad_segs=256).covers(test_boundary)
assert not test_origin.buffer(RADIUS_M - SLACK_M, quad_segs=256).covers(test_boundary)
''')
s=s.replace('sites_all_PA=int(len(sites)), sites_in_Allegheny=sites_inside, sites_outside_Allegheny=sites_outside,', 'valid_2024_observation_rows=int(len(obs)), sites_all_PA=int(len(sites)), sites_in_Allegheny=sites_inside, sites_outside_Allegheny=sites_outside,')
s=s.replace('''# Additional data-provenance summary row separates monitor counts from people.
records.append({**common, "bound":"monitor_inventory", "population_near_monitor_sites":np.nan,
                "percent_of_county_population":np.nan, "tracts_in_bound":np.nan})
out=pd.DataFrame(records)
out.to_csv(OUT/"population_claim_check.csv", index=False, float_format="%.4f")
''','''out=pd.DataFrame(records)
out.to_csv(OUT/"population_claim_check.csv", index=False, float_format="%.4f")

note = f\"\"\"# Decision note: 5 km PM2.5 monitor proximity is not measured resident exposure

**Decision: reject the claim as worded.** The 2024 file documents ambient PM2.5 measurements at fixed sites, not individual residents’ exposures. A 5 km radius is a proximity screen; it does not establish that a nearby person was measured, breathed the site concentration, or had a known personal dose. The available inputs cannot identify how many residents had measured personal exposure.

For the narrower, supportable question—how many Allegheny County residents may live within 5 km of a Pennsylvania PM2.5 site with at least one valid 2024 observation—the tract-total bounds are **344,316–640,196 people (27.8%–51.7%)**, from a supplied tract-population denominator of **1,238,177**. The lower bound counts the population of tracts wholly covered by the 5 km site-buffer union (145 tracts); the upper bound counts all population in tracts touched by it (234). These are conservative identification bounds, not confidence intervals or a point estimate: exact resident locations within partially covered tracts are unknown.

The inventory includes **50 Pennsylvania sites** (8 in Allegheny, 42 elsewhere); external PA sites were included. None of the outside-county sites is within 5 km of an Allegheny tract; the nearest is about 5.33 km away. Thus county sites determine this county result, though the statewide inventory was checked as requested. Site eligibility requires only one nonnegative 2024 observation; the input has 40,693 valid PA records with mixed sample durations, not evidence of complete annual monitoring.

Distances are straight-line planar distances from tract polygons to site points in EPSG:26918, using a 5,000 m threshold. Buffers use 0.1 m inward/outward slack to keep the bounds conservative. Population comes from `acs_pa.csv` `total_population_est`; its vintage is not specified in the supplied file. Tract populations are not spatially allocated. No results imply network access, ambient concentration uniformity, personal exposure, health impact, or service coverage.

See `population_claim_check.csv` for the bounds and definitions; `analysis.py` reproduces the calculation and includes input/accounting and boundary tests.
\"\"\"
(OUT/"decision_note.md").write_text(note)
''')
p.write_text(s)
print('updated')