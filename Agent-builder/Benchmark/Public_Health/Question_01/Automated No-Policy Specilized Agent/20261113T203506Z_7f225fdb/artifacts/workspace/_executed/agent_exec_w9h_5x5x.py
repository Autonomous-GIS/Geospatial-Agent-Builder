import os, pandas as pd, json, numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(D/'places_nyc_tracts.csv')
x=df.copy(); x['prev']=pd.to_numeric(x.casthma_crudeprev)
assert len(x)==2231 and x.tractfips.nunique()==2231
assert x.prev.notna().all()
x=x.sort_values(['prev','tractfips'],ascending=[False,True]).reset_index(drop=True)
n=int(np.ceil(len(x)*.10)); z=x.iloc[:n]
print('top decile n',len(z),'cut',z.prev.min(),'borough counts',z.countyname.value_counts().to_dict())
# verify exact category totals and top end ties
print('>=14.6',int((x.prev>=14.6).sum()),'distribution',x[x.prev>=14.6].countyname.value_counts().to_dict())
print('highest',x[['tractfips','countyname','prev','casthma_crude95ci']].head(5).to_dict('records'))
# Update factual record to use exact top-224 rows
p=W/'skill_task_state.json'; s=json.loads(p.read_text())
s['verified_evidence']['top_decile_borough_counts']=z.countyname.value_counts().to_dict()
s['validation_gates']['top_decile_exact_row_count']=bool(len(z)==224)
s['validation_gates']['top_decile_counts_sum_to_224']=bool(sum(z.countyname.value_counts())==224)
p.write_text(json.dumps(s,indent=2))
print('data file size', (D/'places_nyc_tracts.csv').stat().st_size)
print('CSV columns year-like',[c for c in df.columns if 'year' in c.lower() or 'date' in c.lower() or 'source' in c.lower() or 'vintage' in c.lower()])
print('geo missing',df.geolocation.isna().sum(),'prevalence source CI missing',df.casthma_crude95ci.isna().sum())
