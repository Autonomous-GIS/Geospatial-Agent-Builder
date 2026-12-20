import os,pandas as pd
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); c=pd.read_csv(w/'mapped_site_values.csv')
print(c.n_unique_dates.min(),c.n_unique_dates.max(),c[['site_key','n_unique_dates','n_retained_daily_records']].sort_values('n_unique_dates').head(3).to_string(index=False))
print(c[['n_unique_dates','n_retained_daily_records']].describe().to_string())