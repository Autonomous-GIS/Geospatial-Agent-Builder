from pathlib import Path
import os,pandas as pd
W=Path(os.environ['AGENT_WORKSPACE']); c=pd.read_csv(W/'aggregation_comparison.csv'); n=(W/'recovery_note.md').read_text()
print(c[['approach','county_level_value','is_defensible_county_median']].to_string(index=False)); print('first value missing',pd.isna(c.loc[0,'county_level_value'])); print('note size',len(n),'contains files/reason', all(s in n for s in ['not be recovered','17','poverty rate']))