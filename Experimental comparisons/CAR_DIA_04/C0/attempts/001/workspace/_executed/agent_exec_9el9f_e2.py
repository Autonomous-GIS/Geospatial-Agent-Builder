import os,pandas as pd
w=os.environ['AGENT_WORKSPACE']
for f in ['map.png','map_data.csv','decision_note.md','analysis.py']:
 p=os.path.join(w,f); print(f,os.path.getsize(p))
df=pd.read_csv(os.path.join(w,'map_data.csv')); print(df.shape,df.columns.tolist()); print(df.classification_changed.value_counts(dropna=False).to_dict()); print(df.head(2).to_string(index=False))
note=open(os.path.join(w,'decision_note.md')).read(); print('note words',len(note.split())); print(note)