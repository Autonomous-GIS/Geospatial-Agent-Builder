import os,json
from pathlib import Path
import pandas as pd, geopandas as gpd
w=Path(os.environ['AGENT_WORKSPACE']); gp=w/'king_tract_demographics.gpkg'; reportp=w/'join_report.csv'; methodp=w/'methods.md'; statep=w/'skill_task_state.json'
g=gpd.read_file(gp,layer='king_tract_demographics'); zeros=g.loc[g.poverty_universe_est.eq(0),['GEOID','acs_name','total_population_est','below_poverty_est']]
print(zeros.to_dict('records'))
r=pd.read_csv(reportp,dtype=str); add=pd.DataFrame([{'check':'poverty_universe_zero_geoids','value':';'.join(zeros.GEOID.tolist()) or '(none)','details':'Zero-denominator tracts; derived percentage is null.'}]); r=pd.concat([r,add],ignore_index=True); r.to_csv(reportp,index=False)
m=methodp.read_text().replace('A zero or missing denominator would produce null; none of the matched King records has a zero denominator.','A zero or missing denominator produces null; one matched King tract has a zero poverty universe and its derived percentage is therefore null.')
methodp.write_text(m)
st=json.loads(statep.read_text()); st['validation_gates']['zero poverty denominator handled as null']=True; st['unresolved_assumptions'].append('One tract has a zero poverty-universe estimate; its derived percentage is null.')
statep.write_text(json.dumps(st,indent=2))
# final report/method sanity check
assert len(g)==495 and g.below_poverty_pct_est.isna().sum()==1
assert 'one matched King tract has a zero poverty universe' in methodp.read_text()
print('corrected',len(r),'report checks; outputs present')