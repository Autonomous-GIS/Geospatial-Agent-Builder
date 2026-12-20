import os,pandas as pd
w=os.environ['AGENT_WORKSPACE']; p=os.path.join(w,'analysis.py')
s=open(p).read().replace('    result["population_change_category"] = result["classification_change"]\n','')
open(p,'w').write(s)
# regenerate final csv with current script
import runpy
runpy.run_path(p,run_name='__main__')
df=pd.read_csv(os.path.join(w,'threshold_check.csv'))
print('cols',df.columns.tolist(),'rows',len(df),'unique GEOID',df.GEOID.nunique())
print(df.groupby(['within_10km','within_5km']).agg(tracts=('GEOID','size'),population=('population_est','sum')).to_string())
print('class changes',df.classification_change.value_counts().to_dict())
print('pop shares',df.loc[df.within_10km,'population_est'].sum()/df.population_est.sum(),df.loc[df.within_5km,'population_est'].sum()/df.population_est.sum())
