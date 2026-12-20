import os,json,pandas as pd
w=os.environ['AGENT_WORKSPACE']; p=w+'/skill_task_state.json'; st=json.load(open(p))
st['completed']=[x for x in st['completed'] if 'reproject' not in x.lower() or True]
st['completed'].append('Projection sensitivity was independently recomputed in EPSG:5070 and added to analysis.py/results.csv: maximum density change 0.5142%, median absolute change 0.1064%; top-five ordering preserved.')
st['validation_gates'] += ['Passed: alternate EPSG:5070 check gives <0.52% maximum absolute tract-density change and preserves the top-five ranking.','Passed: results.csv contains 1,009 unique GEOIDs; decision_note.md is exactly 400 whitespace-delimited words.']
st['verified_evidence_paths']=['../input/tracts_az.gpkg','../input/roads_az.gpkg','results.csv','diagnostic_summary.json','analysis.py','decision_note.md']
st['next_action']='Deliver the three requested artifacts; note that inventory vintage/completeness and topology are unavailable or unverified.'
json.dump(st,open(p,'w'),indent=2)
D=pd.read_csv(w+'/results.csv',dtype={'GEOID':str})
print(len(D),D.GEOID.nunique(),D.iloc[0][['GEOID','clipped_density_km_per_km2','density_EPSG5070_sensitivity','whole_feature_density_km_per_km2']].to_dict())
for f in ['results.csv','decision_note.md','analysis.py']:print(f,os.path.getsize(w+'/'+f))