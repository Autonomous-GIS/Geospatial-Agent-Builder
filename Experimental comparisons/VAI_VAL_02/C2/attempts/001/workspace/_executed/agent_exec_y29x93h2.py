import os,pandas as pd
from pathlib import Path
x=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'travis_clustering_robustness.csv',dtype={'GEOID':'string'})
mask=x.same_significant_type_both.fillna(False).astype(bool)
assert len(x)==290 and x.GEOID.nunique()==290 and mask.sum()==16
assert (x.loc[mask,'robust_local_result'].to_numpy()==('Robust '+x.loc[mask,'queen_quadrant'].astype(str)).to_numpy()).all()
print('verified n=',len(x),'stable=',int(mask.sum()),'counts',x.robust_local_result.value_counts(dropna=False).to_dict())
print('excluded',x.loc[~x.in_analysis.fillna(False).astype(bool),['GEOID','in_analysis','exclusion_reason']].to_dict('records'))