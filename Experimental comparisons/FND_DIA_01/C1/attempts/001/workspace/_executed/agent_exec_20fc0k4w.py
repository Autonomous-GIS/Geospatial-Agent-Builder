import os
from pathlib import Path
import pandas as pd
p=Path(os.environ['AGENT_WORKSPACE'])/'income_ranking.csv'; print(p.read_text().splitlines()[:3]); print(p.read_text().splitlines()[-2:])
t=pd.read_csv(p,dtype={'GEOID':'string'}); v=t[t.income_estimate_usd.notna()]
assert len(t)==707 and t.GEOID.nunique()==707 and len(v)==690
assert t.loc[t.income_estimate_usd.isna(),'rank'].isna().all()
assert v.iloc[0]['income_estimate_usd']==250001 and v.iloc[0]['rank']==1
assert v.income_estimate_usd.is_monotonic_decreasing
assert int((v.income_estimate_usd==250001).sum())==4
print('VALID',len(t),len(v))