import os,pathlib,pandas as pd
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'; d=pd.read_csv(p); w=d[(d.state_fips==53)&d.date_local.str.startswith('2024')]
for dur,g in w.groupby('sample_duration'):
 print(dur,'obscount',g.observation_count.value_counts().sort_index().to_dict())
