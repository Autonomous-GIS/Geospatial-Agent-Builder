import pandas as pd, os
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
c=pd.read_csv(w/'pa_monitor_comparison.csv');s=pd.read_csv(w/'site_coverage.csv')
print('comp',c.shape,'unique site monitor duration',c[['site_id','poc','sample_duration']].drop_duplicates().shape,'mean delta stats',c.change_2024_minus_2023.min(),c.change_2024_minus_2023.max(),'up/down/equal',(c.change_2024_minus_2023>0).sum(),(c.change_2024_minus_2023<0).sum(),(c.change_2024_minus_2023==0).sum())
print('coverage',s.shape,'eligible equals comp?',s.eligible.sum()==len(c),'PA sites represented',s.site_id.nunique(),'no observations cases',((s.days_2023==0)|(s.days_2024==0)).sum())
print('qual durations',c.sample_duration.value_counts().to_dict())
print('sample 24H',c[c.sample_duration=='24 HOUR'].to_string(index=False))
print('bytes',[(p.name,p.stat().st_size) for p in w.glob('*.csv')])