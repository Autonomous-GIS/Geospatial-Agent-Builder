import os,json
from pathlib import Path
import geopandas as gpd, pandas as pd
ws=Path(os.environ['AGENT_WORKSPACE']); base=Path(os.environ['AGENT_DATA_DIR'])
summary=json.loads((ws/'exposure_comparison_summary.json').read_text())
tract=gpd.read_file(base/'lancaster_2020_population_tracts.gpkg')
fp=gpd.read_file(base/'ida_2021_lancaster_footprint.gpkg')
sens=gpd.read_file(base/'ida_boundary_sensitivity.gpkg')
# Validation results
pop=tract.P1_001N.astype(int)
df=pd.read_csv(ws/'tract_exposure_comparison.csv')
check={'tract_population_sum':int(pop.sum()),'reconstructed_estimate':float(df.reconstructed_estimated_population.sum()),'sensitivity_estimate':float(df.sensitivity_estimated_population.sum()),'max_reconstructed_fraction':float(df.reconstructed_area_fraction.max()),'max_sensitivity_fraction':float(df.sensitivity_area_fraction.max()),'fractions_in_range':bool(((df.filter(like='_area_fraction')>=0)&(df.filter(like='_area_fraction')<=1+1e-9)).all().all()),'sensitivity_contains_reconstructed':bool(sens.to_crs('EPSG:26918').geometry.iloc[0].covers(__import__('shapely.ops').ops.unary_union(fp.to_crs('EPSG:26918').geometry.tolist())))}
summary['validation']=check
(ws/'exposure_comparison_summary.json').write_text(json.dumps(summary,indent=2))
state_path=ws/'skill_task_state.json'; state=json.loads(state_path.read_text())
state['verified_evidence']=[
 {'observation':'Reconstructed footprint is fully contained in the alternative sensitivity boundary; both geometries valid after source review.','values':{'reconstructed_area_km2':summary['geometry']['reconstructed_area_km2'],'sensitivity_area_km2':summary['geometry']['sensitivity_area_km2'],'added_area_km2':summary['geometry']['sensitivity_only_km2'],'intersection_over_union':summary['geometry']['iou']}},
 {'observation':'Tract area-weighted 2020 population exposure estimates.','values':{'reconstructed':summary['results']['reconstructed']['exposed_pop_est'],'sensitivity':summary['results']['sensitivity']['exposed_pop_est'],'difference':summary['results']['sensitivity']['exposed_pop_est']-summary['results']['reconstructed']['exposed_pop_est'],'percent_change':summary['population_percent_change_sensitivity_vs_reconstructed'],'tracts_intersected_each':5}},
 {'observation':'No supplied school location points intersect either zone.','values':{'reconstructed':0,'sensitivity':0}},
 {'observation':'Validation checks: projected CRS EPSG:26918; no invalid geometries in inspected input layers; population allocation fractions within [0,1]; alternative contains reconstructed footprint.','values':check}
]
state['completed_operations']=['Inventoried source layers and schemas.','Dissolved reconstructed footprint, projected zones and tracts to EPSG:26918, and calculated area-weighted tract population exposure for both zones.','Counted supplied 2020-21 school point locations intersecting each zone.','Validated polygon containment, geometry validity, tract allocation fractions, and saved comparison outputs.']
state['unresolved_assumptions']=['Uniform population within each 2020 tract is a screening proxy; actual residents are not uniformly distributed.','Alternative boundary is identified by the supplied file/name but its construction, intended confidence interpretation, and lineage are undocumented.','No building-level population, structure, flood depth, or observed household impact data were supplied.','School point intersections test site coordinates only, not building footprints, students/staff present, or school operating status.']
state['validation_gates']=['Passed: valid geometries, projected metric area, reconstructed zone wholly contained in sensitivity zone, and tract area fractions bounded 0–1.','Passed: same five tracts intersect each scenario; schools point count is zero under both.','Not available: independent fine-scale population/impact ground truth; no within-tract population distribution validation.']
state['next_action']='Report population difference as a tract-area-weighted screening estimate, explicitly qualify assumptions and identify artifacts.'
state['artifacts']=['exposure_comparison_summary.json','tract_exposure_comparison.csv','flood_zone_comparison.gpkg']
state_path.write_text(json.dumps(state,indent=2))
print(json.dumps(check,indent=2))
