import os, runpy, geopandas as gpd, pandas as pd, json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
runpy.run_path(str(w/'analysis.py'),run_name='__main__')
g=gpd.read_file(w/'validated_tracts.gpkg')
a=pd.read_csv(w/'coverage_audit.csv')
assert len(g)==1115 and g.GEOID.nunique()==1115 and g.geometry.is_valid.all()
assert int(g.usable_both.sum())==1102
assert abs(a.loc[a.category=='USABLE_FOR_BOTH_COMPARISONS','population_share_pct'].iloc[0]-99.5588949266)<1e-8
assert (a.loc[a.category=='UNMATCHED_GEOMETRY','tract_count'].iloc[0]==0)
assert (a.loc[a.category=='ACS_RECORDS_WITHOUT_TRACT_GEOMETRY','tract_count'].iloc[0]==0)
print('final checks OK; artifacts:',[(n,(w/n).stat().st_size) for n in ['validated_tracts.gpkg','coverage_audit.csv','decision_note.md','analysis.py']])