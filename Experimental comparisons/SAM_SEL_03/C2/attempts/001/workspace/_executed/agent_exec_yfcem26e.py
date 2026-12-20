import os,pandas as pd
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); r=pd.read_csv(ws/'results.csv'); h=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'hospitals.csv'); openaz=h[(h.state=='AZ')&(h.status=='OPEN')]
print('open sources',openaz.source.value_counts(dropna=False).to_dict())
print('results columns',r.columns.tolist(),'rows',len(r),'flagged',int(r.no_internal_hospital_within_10km.sum()),'zero count',int((r.open_hospital_count_within_tract==0).sum()),'internal hospital count totals',int(r.open_hospital_count_within_tract.sum()))
print('all internal have dist <=10?',bool((r.loc[r.open_hospital_count_within_tract>0,'nearest_distance_km']<=10).all()))
print(r.head(4).to_string(index=False))
print('word count note pending')