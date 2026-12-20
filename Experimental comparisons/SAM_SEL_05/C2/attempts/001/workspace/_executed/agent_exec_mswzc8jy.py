import os,pathlib,subprocess,pandas as pd,json
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
print('files:',[(p.name,p.exists(),p.stat().st_size if p.exists() else None) for p in [W/'results.csv',W/'decision_note.md',W/'analysis.py']])
print('script excerpt:'); print('\n'.join((W/'analysis.py').read_text().splitlines()[65:105]))
print('result summary rows',len(pd.read_csv(W/'results.csv')))
print('note words',len((W/'decision_note.md').read_text().split()))