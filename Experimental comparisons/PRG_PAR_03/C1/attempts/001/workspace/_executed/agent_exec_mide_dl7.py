import os,pandas as pd
ws=os.environ['AGENT_WORKSPACE']; p=os.path.join(ws,'results.csv')
d=pd.read_csv(p)
print('shape',d.shape,'columns',d.columns.tolist())
print('counts',d[['boundary_review_0m','boundary_review_10m','within_travis_polygon']].sum().to_dict())
print('distance min/max',d.boundary_distance_m.min(),d.boundary_distance_m.max())
print('invalid coord etc',d.hospital_id.nunique(),d[['hospital_id','boundary_distance_m']].sort_values('boundary_distance_m').head(3).to_dict('records'))
print('csv bytes',os.path.getsize(p))