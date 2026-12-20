import pandas as pd, numpy as np, re, os, json
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); df=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'places_nyc_tracts.csv')
df['v']=pd.to_numeric(df.casthma_crudeprev)
df['borough']=df.countyname.map({'Bronx':'Bronx','Kings':'Brooklyn','New York':'Manhattan','Queens':'Queens','Richmond':'Staten Island'})
df=df.sort_values(['v','tractfips'],ascending=[False,True]).reset_index(drop=True);df['rank']=np.arange(1,len(df)+1)
for n in [10,20]:
 cut=df.iloc[n-1].v
 allties=df[df.v>=cut]
 print('N',n,'cut',cut,'exact topN borough counts',df.head(n).borough.value_counts().to_dict(),'tie-inclusive count',len(allties),'tie-inclusive counts',allties.borough.value_counts().to_dict())
print('\n>=14 by borough',df[df.v>=14].groupby('borough').size().to_dict())
# top 10 rows and borough-level summaries
print(df.head(10)[['rank','borough','tractfips','totalpop18plus','v','casthma_crude95ci']].to_string(index=False))
print('\n>=14 bbox by borough (centroid coords)')
loc=df.geolocation.str.extract(r'POINT \(([-0-9.]+)\s+([-0-9.]+)\)'); df[['lon','lat']]=loc.astype(float)
print(df[df.v>=14].groupby('borough').agg(n=('tractfips','size'),min_lat=('lat','min'),max_lat=('lat','max'),min_lon=('lon','min'),max_lon=('lon','max')).round(3).to_string())
print('\nBorough mean precise',df.groupby('borough').v.mean().to_dict())
# Rewrite state correcting facts and validation
p=W/'skill_task_state.json'; s=json.loads(p.read_text())
s['verified_evidence'][2]={'observation':'Among the exact top 20 rows, Bronx 11, Brooklyn 8, Queens 1; Manhattan and Staten Island 0. At the top-20 cutoff (14.4%), include all tied estimates: 23 tracts total (Bronx 12, Brooklyn 10, Queens 1). Forty tracts have estimates >=14.0% (Bronx 23, Brooklyn 15, Queens 1, Staten Island 1).','artifact':'nyc_asthma_tract_rankings.csv'}
s['completed_operations'][-1]='Saved full ranked table, exact top-20 list, and borough-summary CSV artifacts; verified top-20 ties.'
s['unresolved_assumptions'].append('Exact rank 20 is tied at 14.4%; a tie-inclusive high-estimate group contains 23 tracts.')
s['next_action']='Present top tract rankings and top-tail geographic distribution, explicitly flag source vintage and model-estimate uncertainty.'
p.write_text(json.dumps(s,indent=2))
