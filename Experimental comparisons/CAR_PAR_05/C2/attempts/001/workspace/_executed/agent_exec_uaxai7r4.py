from pathlib import Path
import os,pandas as pd,json
from PIL import Image
ws=Path(os.environ['AGENT_WORKSPACE']); df=pd.read_csv(ws/'map_data.csv'); note=(ws/'decision_note.md').read_text(); st=json.loads((ws/'skill_task_state.json').read_text())
print('note words',len(note.split())); print('q',df.quantile_class.value_counts().sort_index().to_dict());print('FJ',df.natural_breaks_class.value_counts().sort_index().to_dict());print('note says counts?', [line for line in note.splitlines() if 'counts by class' in line or 'counts:' in line]);print('natural labels',df.natural_breaks_label.dropna().drop_duplicates().tolist());print('unique',df.GEOID.nunique(),len(df),'missing',df.poverty_rate.isna().sum());print('png',Image.open(ws/'map_a.png').size,Image.open(ws/'map_b.png').size)
