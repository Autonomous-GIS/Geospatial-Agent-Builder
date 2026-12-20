import os, pandas as pd, geopandas as gpd
ws=os.environ['AGENT_WORKSPACE']; files=['validated_facilities.gpkg','validation.csv','decision_note.md','analysis.py']
for f in files: print(f,os.path.getsize(os.path.join(ws,f)))
g=gpd.read_file(os.path.join(ws,'validated_facilities.gpkg'),layer='facilities'); v=pd.read_csv(os.path.join(ws,'validation.csv'))
print('layer',len(g),g.crs,g.geom_type.value_counts().to_dict(),'fields',len(g.columns)-1)
print('validation statuses',v.status.value_counts().to_dict(),'failed',v.loc[v.status=='FAIL','test_id'].tolist())
print('note words',len(open(os.path.join(ws,'decision_note.md')).read().split()))