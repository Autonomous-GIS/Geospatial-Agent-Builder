import os,pathlib,re,pandas as pd,json
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); note=(W/'decision_note.md').read_text(); print('note words',len(re.findall(r"\b[\w.-]+\b",note))); print(note)
print('\nCSV sample\n',pd.read_csv(W/'map_data.csv').head(3).to_string(index=False))
