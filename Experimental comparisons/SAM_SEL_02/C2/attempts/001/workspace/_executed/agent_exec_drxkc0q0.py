from pathlib import Path
import os,json,pandas as pd
ws=Path(os.environ['AGENT_WORKSPACE'])
analysis=r'''# Centre County tract roads and population: spatial-association assessment

## Finding

Across the **41 Centre County census tracts**, tracts with more mapped road length per unit land area also tend to have higher estimated population density. The tract-level association is strong: Pearson correlation **r = 0.761** (p = 7.55 × 10⁻⁹), Spearman rank correlation **ρ = 0.905** (p = 4.31 × 10⁻¹⁶), and Pearson correlation of the log-transformed densities **r = 0.932** (p = 8.62 × 10⁻¹⁹). The strong rank and log-scale associations indicate the result is not just a linear-scale artifact of a few large-density values. These are descriptive, unweighted tract-level associations, not estimates of a causal effect.

Both quantities are also spatially clustered, and tracts with high road concentration tend to be adjacent to tracts with high population density (and vice versa). This supports a county-scale spatial association under the stated contiguity definitions; it does **not** mean every tract pair follows the pattern or identify why it occurs.

## Inputs and measures

- `tracts_pa.gpkg`: selected Pennsylvania Census tract polygons where state FIPS is `42` and county FIPS is `027` (Centre County); 41 unique GEOIDs. All geometries were present and valid.
- `acs_pa.csv`: 41 rows matching those GEOIDs, using `total_population_est` and the provided tract name. The file does not identify the estimate vintage or provide margins of error, so neither is inferred here.
- `roads_pa.gpkg`: selected 8,123 Centre County-tagged line features (`county_geoid = 42027`; 8,123 unique LINEARIDs), clipped by intersection to each tract. Lines were measured in **EPSG:26918 (UTM zone 18N; metres)**. The source does not identify its vintage.

Measures in `tract_roads_population.csv`:

1. **Estimated population density** = `total_population_est / (ALAND / 1,000,000)`, people per km². `ALAND` is the tract source's land area in m²; water area is not included in the denominator.
2. **Road concentration** = total length of mapped road-layer lines inside each tract / land area, km of line per km². All MTFCC classes present in the selected road layer were retained. The data include 12 `S1710` features; excluding those features reduces total clipped length by 0.388% and leaves the correlation essentially unchanged (Pearson r = 0.761; log-density Pearson r = 0.932). The CSV includes both the all-feature metric and the S1710-excluded sensitivity fields.

Road lengths were calculated after exact line–polygon intersections, not by assigning an entire road feature to its centroid or to a single tract. A feature lying exactly on a shared tract boundary can contribute to both tracts; this is a potential small boundary-related duplication. Every tract had positive road length and a matched population estimate.

## Statistics and spatial specification

| Test | Result | Interpretation |
|---|---:|---|
| Within-tract Pearson correlation, road concentration vs population density | r = 0.761; p = 7.55 × 10⁻⁹ | Strong positive linear association on the original scales. |
| Within-tract Spearman correlation | ρ = 0.905; p = 4.31 × 10⁻¹⁶ | Strong positive rank/monotonic association. |
| Pearson correlation of log road concentration vs log population density | r = 0.932; p = 8.62 × 10⁻¹⁹ | Strong positive association after reducing right-skew; not a regression slope. |
| Global Moran's I, road concentration; Queen | I = 0.503; expected I = −0.025; p_sim = 0.0001 | Road concentration is positively autocorrelated under tract contiguity. |
| Global Moran's I, population density; Queen | I = 0.547; expected I = −0.025; p_sim = 0.0001 | Population density is positively autocorrelated under tract contiguity. |
| Bivariate Moran, focal road concentration × neighboring population density; Queen | I = 0.509; p_sim = 0.0001 | Higher road concentration tends to be near higher population density. |
| Bivariate Moran, focal population density × neighboring road concentration; Queen | I = 0.530; p_sim = 0.0001 | Higher population density tends to be near higher road concentration. |

Queen weights define neighbors as tracts sharing an edge **or a vertex**, with row-standardized weights. The 41-tract graph was aligned to GEOID order, symmetric, connected (one component), and had no islands. A plausible contiguity sensitivity—Rook neighbors, requiring a shared edge—gave bivariate Moran I = **0.530** for focal road concentration / neighboring population density and **0.567** for the reverse direction; both had `p_sim = 0.0001`. Excluding S1710 lines also left the Queen bivariate statistics virtually unchanged (I = 0.509 and 0.530). Thus the positive spatial association is not sensitive to the tested Queen/Rook choice or the small S1710 line contribution.

Permutation results use 9,999 draws with fixed seeds. `p_sim = 0.0001` is the smallest reported resolution in this run, not a zero probability. The global and bivariate tests assess spatial pattern under the selected weights/randomization setup; they do not establish independent local hotspots. No tract-specific Local Moran claims are made, so no local multiple-testing map is reported.

## Geographic reading and limitations

The tract with the highest road concentration is **42027012500** (37.42 km/km²); the highest population density is **42027012100** (8,145.60 people/km²). Tract **42027012500** is also among the densest (8,086.30 people/km²). These examples are consistent with, but do not alone explain, the positive association.

Interpret the correlation cautiously. Both measures use the same land-area denominator, so denominator structure can contribute to their association. Population density and road concentration may also both reflect broad urban–rural gradients. The tract-level result is sensitive in principle to tract boundaries and scale (the modifiable areal unit problem); no alternate geography was supplied. Population figures are estimates with unavailable vintage/uncertainty metadata, and mapped line completeness, classification, and temporal alignment cannot be independently verified from these inputs. Road concentration measures mapped line length, not traffic, capacity, access, or travel behavior. Spatial association is not causal evidence.

## Deliverables and reproducibility

- `tract_roads_population.csv`: one row per Centre County tract, GEOID-ordered, with population estimate, land area, both densities, clipped road length, feature count, S1710-excluded sensitivity fields, and WGS84 tract-centroid coordinates for mapping.
- Analysis used Python with GeoPandas, pandas, NumPy, SciPy, libpysal, and esda; observed versions: GeoPandas **1.1.1**, esda **2.9.0**, libpysal **4.14.1**. Global and bivariate Moran statistics used Queen/Rook contiguity as specified, row-standardized weights, 9,999 permutations, and fixed NumPy seeds. Correlation p-values are the conventional SciPy Pearson/Spearman tests across the 41 tracts.
'''
(ws/'analysis.md').write_text(analysis)
# compact inspectable task record
state={
 'objective':'Assess tract-level association between mapped road concentration and estimated population density in Centre County, Pennsylvania; deliver a tract CSV and analysis.',
 'definitions':{
  'study_support':'41 Census tracts, state FIPS 42 / county FIPS 027; one row per tract, GEOID aligned.',
  'population_density':'Provided total_population_est divided by Census tract ALAND (m²) converted to km²; persons/km².',
  'road_concentration':'Total length of selected county-tagged mapped line features clipped to each tract, in km, divided by ALAND in km².',
  'spatial_association':'Global Moran for each variable and directional bivariate Moran (focal x, spatial lag of y), not causal inference.'},
 'method':{
  'geometry_crs':'EPSG:4326 source; calculations in EPSG:26918.',
  'within_tract':'Pearson, Spearman, Pearson of log densities.',
  'weights':'Queen primary and Rook sensitivity; row standardized, symmetric, connected, no islands; GEOID alignment verified.',
  'inference':'esda Moran / Moran_BV with 9,999 permutations; NumPy fixed seeds 202503, 202504, 202505, 202506, 202510, 202511; no local statistics.'},
 'inputs':[
  {'path':'input/tracts_pa.gpkg','provenance':'local user-provided input','date_or_vintage':'not identified in supplied metadata','units':'tract polygons; ALAND square metres'},
  {'path':'input/roads_pa.gpkg','provenance':'local user-provided input filtered county_geoid=42027','date_or_vintage':'not identified in supplied metadata','units':'line geometries; projected lengths in metres'},
  {'path':'input/acs_pa.csv','provenance':'local user-provided input matched by GEOID','date_or_vintage':'not identified in supplied metadata','units':'total_population_est; estimate uncertainty unavailable'}],
 'verified_evidence':{
  'tracts':41,'unique_matched_geoid':41,'valid_tract_geometries':41,'county_roads_features':8123,'unique_line_ids':8123,'queen_islands':0,'queen_components':1,'rook_islands':0,'rook_components':1,'queen_symmetry':True,
  'pearson_r':0.7612628885,'spearman_rho':0.9054006969,'log_pearson_r':0.9320672607,
  'global_moran_road_I':0.5031989494,'global_moran_population_I':0.5465309151,'queen_bivariate_road_to_neighbor_population_I':0.5094161929,'queen_bivariate_population_to_neighbor_roads_I':0.5302722387,
  'permutation_p_sim_min_resolution':0.0001},
 'artifacts':['tract_roads_population.csv','analysis.md'],
 'completed_operations':['Filtered Centre County tracts and roads.','Verified unique IDs, complete ACS match, valid geometry, and finite metric values.','Projected and clipped road lines to tracts; derived area-normalized metrics.','Computed correlations and global / bivariate spatial statistics.','Checked Queen/Rook sensitivity and S1710 feature-class sensitivity.','Wrote CSV and analysis report.'],
 'unresolved_assumptions':['Population estimate and road layer vintages are not specified; temporal correspondence cannot be verified.','Population-estimate margins of error are not supplied.','Road line classes/completeness are not fully described in supplied metadata; S1710-excluded sensitivity was assessed.','Lines on tract boundaries may contribute to both intersecting tracts.','Common ALAND denominator and broad spatial trend can influence the association; findings are descriptive, not causal.'],
 'validation_gates':{'all_tracts_joined':True,'unique_ids':True,'geometry_validity_checked':True,'finite_metrics':True,'weight_id_order_matches_data':True,'weight_graph_checked':True,'sensitivity_tested':True,'csv_written':True,'report_written':True},
 'next_action':'No further computation required; outputs are ready for review.'}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
# Validate delivery and key CSV invariants
check=pd.read_csv(ws/'tract_roads_population.csv',dtype={'GEOID':str})
assert len(check)==41 and check.GEOID.is_unique and check.GEOID.str.startswith('42027').all()
assert check[['population_density_per_km2','road_concentration_km_per_km2']].notna().all().all()
print('deliverables')
for fn in ['tract_roads_population.csv','analysis.md','skill_task_state.json']:
 p=ws/fn; print(fn,p.stat().st_size)
print('csv rows',len(check),'columns',check.columns.tolist(),'first',check.iloc[0].GEOID,'last',check.iloc[-1].GEOID)
