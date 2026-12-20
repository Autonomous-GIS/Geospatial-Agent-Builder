import os, pathlib, pandas as pd
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
d=pd.read_csv(w/'map_data.csv'); note=(w/'decision_note.md').read_text()
print('files',[(p.name,p.stat().st_size) for p in [w/'map.png',w/'map_data.csv',w/'decision_note.md',w/'analysis.py']])
print('rows',len(d),'labels unique',d.map_label.is_unique,'states',d.status.unique(),'capacity',d.capacity_record.value_counts().to_dict(),'beds null by class',d.groupby('capacity_record').beds.apply(lambda a:int(a.isna().sum())).to_dict())
print('note words',len(note.split()));print(note)
