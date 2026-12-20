from pathlib import Path
import os,pandas as pd,json
from PIL import Image
ws=Path(os.environ['AGENT_WORKSPACE']); df=pd.read_csv(ws/'map_data.csv')
note=(ws/'decision_note.md').read_text(); state=json.loads((ws/'skill_task_state.json').read_text())
print('files',[(x.name,x.stat().st_size) for x in [ws/'map_a.png',ws/'map_b.png',ws/'map_data.csv',ws/'decision_note.md',ws/'analysis.py']])
print('dimensions',Image.open(ws/'map_a.png').size,Image.open(ws/'map_b.png').size)
print('rows',len(df),'unique IDs',df.GEOID.nunique(),'NA rate',df.poverty_rate.isna().sum(),'NA classes',df.quantile_class.isna().sum(),df.natural_breaks_class.isna().sum())
print('rate range',df.poverty_rate.min(),df.poverty_rate.max())
print('q counts',df.quantile_class.value_counts().sort_index().to_dict(),'nb counts',df.natural_breaks_class.value_counts().sort_index().to_dict())
print('note words',len(note.split()),'phrase checks',all(t in note for t in ['margin','unavailable','planning']))
print('csv missing row',df.loc[df.poverty_rate.isna(),['GEOID','poverty_universe_est','below_poverty_est','rate_status']].to_dict('records'))
print('bounds labels',df[['quantile_label','natural_breaks_label']].drop_duplicates().head(7).to_string(index=False))