import os,pandas as pd
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); df=pd.read_csv(ws/'results.csv')
print(df.to_string(index=False))
print('word estimate shares summary means',df.developed_share_mean_unweighted.iloc[0],df.developed_share_median.iloc[0],df.developed_share_sd.iloc[0],df.developed_share_min.iloc[0],df.developed_share_max.iloc[0])
print('files',[(p.name,p.stat().st_size) for p in ws.iterdir() if p.is_file()])