import pandas as pd,os
from pathlib import Path
x=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'monitored_counties_2024.csv')
print(x[['rank_peak_daily_mean','county_name','peak_daily_mean_ug_m3','peak_date_local']].to_string(index=False))