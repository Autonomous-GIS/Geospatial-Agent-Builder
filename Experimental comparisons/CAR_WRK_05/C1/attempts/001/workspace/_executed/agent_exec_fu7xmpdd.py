import os, pandas as pd, json
from pathlib import Path
from PIL import Image
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
expected=['monitor_map.png','landcover_context_map.png','mapped_values.csv','decision_note.md','analysis.py']
print('exists', {f:(W/f).is_file() for f in expected})
# Independent recheck exported means/counts and support against source.
src=pd.read_csv(D/'pm25_daily.csv')
src=src[(src.state_fips==53)&(src.county_fips==33)&(src.date_local.str.startswith('2024'))&(src.sample_duration=='24-HR BLK AVG')]
out=pd.read_csv(W/'mapped_values.csv')
for r in out.itertuples():
 q=src[(src.site_num==r.site_num)&(src.poc==r.poc)]
 print(int(r.site_num),len(q),round(q.pm25_daily_mean.mean(),4),r.n_observations,round(r.mean_pm25,4),q.units.nunique(),q.latitude.nunique(),q.longitude.nunique())
print('maps',[(f,Image.open(W/f).size) for f in expected[:2]])
print('note words',len((W/'decision_note.md').read_text().split()))
