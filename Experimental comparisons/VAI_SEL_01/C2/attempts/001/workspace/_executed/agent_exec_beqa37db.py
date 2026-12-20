import os,pandas as pd,json
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); p=W/'maricopa_indicator_comparison.csv'; df=pd.read_csv(p,dtype={'GEOID':str}); md=(W/'recommendation.md').read_text(); st=json.loads((W/'skill_task_state.json').read_text())
assert len(df)==1009 and df.GEOID.is_unique and df.notna().all().all()
assert df.review_rank_nearest_open_acute_or_critical_km.min()==1
assert df.nearest_open_general_acute_or_critical_km.is_monotonic_decreasing
assert 'nearest_open_general_acute_or_critical_km' in df.columns and 'Recommendation' in md
print('validation passed; rows',len(df),'columns',len(df.columns),'first record',df.iloc[0][['GEOID','nearest_open_general_acute_or_critical_km','tract_land_area_sqkm']].to_dict())