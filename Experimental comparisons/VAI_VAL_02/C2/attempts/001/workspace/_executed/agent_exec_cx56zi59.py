import json, os
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
state={
  'objective':'Assess robustness of the reported spatial clustering pattern of census-tract poverty rates in Travis County, Texas, across two reasonable definitions of nearby tracts.',
  'definitions':{'unit':'Census tract within Travis County, Texas (county FIPS 48453; GEOID stable ID).','response':'below_poverty_est / poverty_universe_est (ACS poverty universe), not total-population poverty rate.','cluster_construct':'Local Moran association (HH/LL clusters; HL/LH outliers), with global Moran as overall context. This assesses local spatial association, not causal processes or risk.'},
  'method':'Compare Queen contiguity on tract polygons with a symmetric union of each tract centroid’s 4 nearest neighbors in local projected coordinates. Row-standardized weights. 9,999 permutation Local Moran per tract; BH FDR across 290 tests separately by graph at q=0.05. 9,999-permutation global Moran per graph.',
  'inputs':[{'path':str(Path(os.environ['AGENT_DATA_DIR'])/'acs_tx.csv'),'date_vintage':'Not specified in input metadata','units':'Counts/estimates; poverty rate calculated as below_poverty_est / poverty_universe_est','provenance':'User-provided local file; no external source verification available.'},{'path':str(Path(os.environ['AGENT_DATA_DIR'])/'tracts_tx.gpkg'),'date_vintage':'Not specified in input metadata','units':'Polygon geometries, EPSG:4326','provenance':'User-provided local file.'}],
  'evidence_artifacts':[], 'operations_completed':['Inspected table schema, geometry CRS, and available Python GIS package versions.'],
  'unresolved_assumptions':['ACS estimate vintage and tract geometry vintage not identified in the supplied files.','Centroid KNN models proximity by straight-line centroid distance, not travel/network connectivity; no population-denominator uncertainty modeled.','The task provides no exact source, timeframe, or operational definition of the initially reported pattern; local Moran HH/LL association is the explicit operationalization used here.'],
  'validation_gates':['Reconcile ACS-geometry tract IDs and counts; verify unique IDs and positive denominators.','Check graph node alignment, isolates/components/degrees and KNN distances.','Check all output statistics finite and labels align by GEOID; run reproducible permutations.','Report global and local evidence, FDR, sensitivity, and limits; do not imply causal risk.'],
  'next_action':'Join Travis tracts to ACS estimates, construct both graphs, calculate and compare global/local Moran results, validate and save outputs.'
}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print(w/'skill_task_state.json')