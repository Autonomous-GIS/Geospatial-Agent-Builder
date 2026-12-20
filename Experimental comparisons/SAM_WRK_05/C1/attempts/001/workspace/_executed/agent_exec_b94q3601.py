import geopandas as gpd,pandas as pd,pathlib,os,json,numpy as np
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']);D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(ws/'clusters.gpkg'); sm=pd.read_csv(ws/'cluster_summary.csv'); ac=pd.read_csv(D/'acs_az.csv'); ac=ac[(ac.state==4)&(ac.county==21)]
print('layer',len(g),'valid',g.geometry.is_valid.all(),'crs',g.crs,'geoid dup',g.GEOID.duplicated().sum(),'ids',g.cluster_id.value_counts().to_dict())
print('tract estimates included',set(['total_population_est','poverty_universe_est','below_poverty_est']).issubset(g.columns))
print('outputs sum population',sm.population_est.sum(),'below',sm.below_poverty_est.sum(),'summary tracts',sm.n_tracts.sum())
print('zero universe',int((ac.poverty_universe_est==0).sum()),'missing acs estimates',ac[['total_population_est','poverty_universe_est','below_poverty_est']].isna().sum().to_dict())
for f in ['clusters.gpkg','cluster_summary.csv','decision_note.md','analysis.py']:
 print(f,(ws/f).stat().st_size)
state=json.loads((ws/'skill_task_state.json').read_text());state['verified_evidence'] += ["Analysis run generated clusters.gpkg (8 valid selected polygons, EPSG:4326), cluster_summary.csv (four components), and a 305-word decision note.","Validation: output GEOIDs unique; 8 selected tract geometries valid; estimate attributes retained; summary sums are 27,028 population and 5,497 below poverty.","Sensitivity: 75th-percentile screen selected 8 / 4 components; paired 70th selected 12 / 6 and 80th selected 5 / 2; queen adjacency at p75 also 4 components.","The two multi-tract cores persist at p80 (C01 contracts from 3 to 2 tracts; C02 remains 3); the p70 screen expands C02 into a connected 5-tract component."]
state['completed_operations']=["Filtered to 95 Pinal polygons, joined ACS rows 1:1 on Census GEOID.","Calculated tract poverty rates and nearest distance to 135 Arizona OPEN hospitals from representative points using EPSG:26912.","Applied paired county-relative 70th, 75th and 80th percentile thresholds; constructed rook (>1m shared boundary) and queen adjacency components.","Wrote and validated requested deliverables in AGENT_WORKSPACE; decision_note.md is below 400 words."]
state['unresolved_assumptions'] += ["One Pinal tract has a zero poverty universe and is excluded from poverty-rate percentile calculation; it cannot qualify for joint screen.","Threshold ranking cannot incorporate ACS margins of error because none are supplied."]
state['next_action']="Review decision note and optional deliverables; conduct local confirmation before interpreting tract-level priorities as actionable access gaps."
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
