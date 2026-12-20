import os, pandas as pd, numpy as np
from pathlib import Path
from PIL import Image
ws=Path(os.environ['AGENT_WORKSPACE'])
d=pd.read_csv(ws/'map_data.csv',dtype={'GEOID':str})
print('outputs',[(p.name,p.stat().st_size) for p in [ws/'map.png',ws/'map_data.csv',ws/'decision_note.md',ws/'analysis.py']])
print('png',Image.open(ws/'map.png').size)
print('rows, unique, geoid width',len(d),d.GEOID.nunique(),d.GEOID.str.len().value_counts().to_dict())
print('missing and class totals',d.poverty_rate_pct.isna().sum(),d.map_class.value_counts().to_dict())
valid=d.poverty_universe_est.gt(0)
print('ratio max abs error',np.nanmax(np.abs(d.loc[valid,'poverty_rate_pct']-100*d.loc[valid,'below_poverty_est']/d.loc[valid,'poverty_universe_est'])))
print('diff max abs error',np.nanmax(np.abs(d.loc[valid,'difference_pp']-(d.loc[valid,'poverty_rate_pct']-20))))
print('note words',len((ws/'decision_note.md').read_text().split()))
print('legend logic'); txt=(ws/'analysis.py').read_text(); i=txt.index('def classify'); print(txt[i:i+570])