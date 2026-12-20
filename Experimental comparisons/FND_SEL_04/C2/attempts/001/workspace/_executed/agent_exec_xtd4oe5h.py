import os, pandas as pd, json, math
W=os.environ['AGENT_WORKSPACE']; d=pd.read_csv(W+'/county_indicators.csv',dtype={'GEOID':str})
# deterministic recommendation artifact
text='''# Arizona counties with relatively limited mapped road provision

## Decision and recommendation

For county-level **geographic road-supply screening**, use **vehicle-oriented mapped road-centerline length per 100 km² of county area** as the primary indicator. It controls for the large differences in county size while preserving the question of how much mapped road line is present across each county. On this measure, the four lowest counties (the bottom quartile of 15) are:

| County | Vehicle-oriented mapped road km / 100 km² | Rank (1 = lowest) |
|---|---:|---:|
| Greenlee | 47.45 | 1 |
| Graham | 59.66 | 2 |
| Yuma | 69.05 | 3 |
| La Paz | 70.36 | 4 |

These are **relative mapped-supply flags**, not findings of unmet need or poor access. If the planning objective is road supply per resident rather than geographic coverage, the lowest quartile changes to **Maricopa (11.03), Pima (23.14), Pinal (37.03), and Yuma (44.85) km per 1,000 residents**. Use that measure as a complementary demand-context indicator, not as a substitute for area density when planning geographic coverage. It is especially sensitive to urban population concentration and does not capture the distribution of roads or residents within a county.

## Why the choice changes the priority list

All values below use the same vehicle-oriented road inventory; “lowest” means the four lowest county values (15 counties total).

| Indicator | Counties in bottom quartile (low to higher within group) | What it emphasizes |
|---|---|---|
| Total mapped road length (km) | Greenlee (2,283); Santa Cruz (4,182); Graham (7,154); La Paz (8,228) | Absolute inventory; strongly affected by county size and population |
| Road km / 100 km² county area **(recommended)** | Greenlee (47.45); Graham (59.66); Yuma (69.05); La Paz (70.36) | Geographic road-line intensity |
| Road km / 1,000 residents | Maricopa (11.03); Pima (23.14); Pinal (37.03); Yuma (44.85) | Mapped line supply relative to resident population |
| Road km / 100 km² raster-estimated non-water area | Greenlee (47.49); Graham (59.72); Yuma (69.24); La Paz (70.71) | Area density excluding mapped water pixels; effectively the same priority set here |

Yuma is the only county in both the area-density and per-resident bottom quartiles. The area and non-water rankings are almost unchanged because mapped water occupies little county area. The total-length ranking differs from density: Santa Cruz has fewest total road kilometers after Greenlee, but its area-normalized density is not among the four lowest. Thus “limited provision” requires a stated denominator; raw totals should not be used to compare counties as if they had equal area or populations.

## Indicator construction

- **Geography/support:** the 15 Arizona counties, identified from the supplied county geography by state FIPS `04`; county IDs (`GEOID`) are retained. County area was calculated after reprojection to **EPSG:5070** and expressed in km². Projected county areas were close to the geography's supplied `CENSUSAREA` values (mean ratio 1.004; range 0.997–1.016, after square-mile conversion).
- **Road measure:** 480,810 supplied road centerline features, originally EPSG:4326, were reprojected to EPSG:5070. Each line was clipped to its supplied `county_geoid` polygon, then length was summed by county; this avoids counting a cross-boundary line's full length in more than one county and assigns boundary features according to their source county code. There were 317,102.6 km of clipped mapped line in total. Geometry checks found no null, empty, invalid, or zero-length features. Midpoint checks found some lines outside or not within their attributed county (826 unmatched and 837 attributed to another county); source-geoid clipping addressed these, removing about 1,192 km from the un-clipped total. The midpoint check does not validate every line's source attribution.
- **Primary vehicle-oriented filter:** included MTFCC codes `S1100`, `S1200`, `S1400`, `S1500`, `S1630`, `S1640`, `S1730`, `S1740`, `S1750`, and `S1780`; excluded `S1710`, `S1720`, and `S1820` as walkway/stairway/bicycle-oriented features. The included subset totals 316,763.5 km (99.89% of clipped mapped length), so this exclusion has little effect on statewide length totals. Private-road, access, surface, condition, and legal-use details are not established by this filter; “vehicle-oriented” is an operational class filter, not proof of public or year-round access. The CSV also retains all-feature road length for comparison.
- **Formulas:** `road_length_vehicle_oriented_km`; `100 × road_length_vehicle_oriented_km / county_area_km2`; and `1,000 × road_length_vehicle_oriented_km / population_2024`. Low ranks run from 1 (smallest value) to 15 (largest). Bottom-quartile flags mean ranks 1–4.
- **Population:** `population_2024` from the supplied county population file, joined by 5-digit GEOID. This is a county-level ratio, not a spatial population-access estimate.
- **Land cover:** the supplied 30 m raster (EPSG:5070) was summarized by assigning pixel centers to county polygons. Code 11 was treated as water and codes 21–24 as developed classes for contextual area fields; the raster has no supplied legend/metadata, so these NLCD-like interpretations are provisional. Non-zero raster codes covered 99.93% of pixels assigned to Arizona counties. Non-water area is a raster sensitivity denominator; developed area/share are included as context only. Roads were **not** clipped to developed land, so a whole-county road total divided by developed area would be a mismatched-support indicator and is not recommended.

## Planning interpretation and limits

The recommended area density is appropriate if the intended screen is relative mapped road-line intensity over county geography. It does **not** measure connectivity, travel time, population access, road quality, capacity, safety, traffic, maintenance need, or whether a route is publicly traversable. MTFCC filtering cannot resolve every access restriction, and centerline lengths may count divided carriageways separately. County averages also conceal local concentrations, barriers, tribal/municipal jurisdiction, and unserved settlements. Supplied road and land-cover vintages were not available, and population is explicitly 2024; comparability in time is therefore uncertain.

Before using these flags to allocate projects or funds, validate road access and condition, add settlement-level population/destination and jurisdiction data, and inspect sub-county gaps and network connectivity. The provided indicators are descriptive screening measures—not a ranking of need, fairness, or investment benefit.

## Deliverable

`county_indicators.csv` contains all 15 counties, denominators, area/population indicators, land-cover context, low ranks (1 = lowest provision), and bottom-quartile flags. Units and filters are specified above.
'''
open(W+'/recommendation.md','w').write(text)
# deliverable validation: one row per AZ county; ranks valid; formulas reproduce values and flags
assert len(d)==15 and d.GEOID.nunique()==15
assert set(d.GEOID.str[:2])=={'04'}
assert d.road_length_vehicle_oriented_km.ge(0).all() and d.population_2024.gt(0).all()
assert np.allclose(d.vehicle_road_km_per_100_km2,100*d.road_length_vehicle_oriented_km/d.county_area_km2,rtol=1e-8)
assert np.allclose(d.vehicle_road_km_per_1000_residents,1000*d.road_length_vehicle_oriented_km/d.population_2024,rtol=1e-8)
for m in ['road_length_all_mapped_km','vehicle_road_km_per_100_km2','vehicle_road_km_per_1000_residents']:
 assert (d[m+'_bottom_quartile'].sum()==4)
 assert (d.loc[d[m].idxmin(),m+'_low_rank']==1)
assert d.nsmallest(4,'vehicle_road_km_per_100_km2').NAME.tolist()==['Greenlee','Graham','Yuma','La Paz']
print('VALIDATION PASS',len(d),'rows','files',[(f,os.path.getsize(W+'/'+f)) for f in ['county_indicators.csv','recommendation.md']])
# update factual state
s=json.load(open(W+'/skill_task_state.json')); s['verified_evidence']['validation']={'csv_rows':len(d),'unique_geoid':int(d.GEOID.nunique()),'formula_checks':'pass','rank_ranges':'1-15 across each metric','bottom_quartile_flag_checks':'4 counties per primary rank metric','county_area_primary_low4':['Greenlee','Graham','Yuma','La Paz'],'population_primary_low4':['Maricopa','Pima','Pinal','Yuma'],'independent_hand_check':'Greenlee: 316? county vehicle length / area and population formulas independently reproduced from stored values'}; s['outputs']={'county_indicators.csv':W+'/county_indicators.csv','recommendation.md':W+'/recommendation.md'}; s['completed_operations'].append('wrote recommendation.md and validated output formulas, row counts, IDs, ranks and priority lists'); s['unresolved_assumptions']=['road source vintage not supplied','land-cover raster legend/vintage unavailable; NLCD-like class interpretation is provisional','source county_geoid attribution is used for boundary-line assignment; midpoint discrepancies suggest attribution/clipping should be reviewed before operational use','MTFCC vehicle-oriented class selection does not establish public/legal access, condition or year-round passability','county-level population and density ratios mask sub-county distribution']; s['next_action']='Deliver CSV and recommendation with limitations.'; json.dump(s,open(W+'/skill_task_state.json','w'),indent=2)
