import pandas as pd, numpy as np, os, re, json
root=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']
a=pd.read_csv(os.path.join(root,'health_indicator_options.csv')); d=pd.read_csv(os.path.join(root,'places_nyc_tracts.csv'))
print('files', a.shape,d.shape)
print('id dupes',a.tractfips.duplicated().sum(),d.tractfips.duplicated().sum(),'idset equal',set(a.tractfips)==set(d.tractfips))
for v in ['casthma_crudeprev','diabetes_crudeprev']:
 print(v,'missing',d[v].isna().sum(),'matches source',np.allclose(a.set_index('tractfips')[v].sort_index(),d.set_index('tractfips')[v].sort_index()),'min/max',d[v].min(),d[v].max())
 print('CI examples',d[['tractfips',v,v.replace('prev','95ci')]].head(2).to_dict('records'))
 print('CI missing',d[v.replace('prev','95ci')].isna().sum(),'bad parse',sum(len(re.findall(r'-?\d+(?:\.\d+)?',str(z)))!=2 for z in d[v.replace('prev','95ci')]))
print('full output file present',os.path.exists(os.path.join(w,'nyc_tract_priority_flags.csv')),'rows',len(pd.read_csv(os.path.join(w,'nyc_tract_priority_flags.csv'))))
print('summary output',pd.read_csv(os.path.join(w,'nyc_tract_priority_by_borough.csv')).to_dict('records'))
print('source columns time-ish',[c for c in d.columns if any(x in c.lower() for x in ['year','date','time','period','vintage'])])
print('pop fields', d[['totalpopulation','totalpop18plus']].isna().sum().to_dict(),d[['totalpopulation','totalpop18plus']].describe().loc[['min','max']].to_dict())