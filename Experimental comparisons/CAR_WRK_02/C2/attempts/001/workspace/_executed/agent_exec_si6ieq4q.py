import pandas as pd, os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'mapped_sites.csv'
d=pd.read_csv(p)
print(d.columns.tolist());print(d.head(3).to_string(index=False));print(d.groupby('year').agg(n=('site_id','size'),min_days=('valid_days','min'),max_days=('valid_days','max'),min_mean=('annual_mean_pm25_ug_m3','min'),max_mean=('annual_mean_pm25_ug_m3','max')).to_string())
