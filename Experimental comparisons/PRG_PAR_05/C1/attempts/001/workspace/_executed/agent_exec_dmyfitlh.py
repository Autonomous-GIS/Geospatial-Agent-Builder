import os,subprocess,sys,json,pandas as pd
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); p=subprocess.run([sys.executable,'-m','pytest','-q',str(w/'test_analysis.py')],capture_output=True,text=True)
df=pd.read_csv(w/'results.csv'); print('pytest',p.returncode,p.stdout.strip()); print('result_rows',len(df),'missing_shares',int(df[['center_developed_share_pct','all_touched_developed_share_pct']].isna().sum().sum())); print('note_words',len((w/'decision_note.md').read_text().split())); print('artifacts',all((w/name).is_file() for name in ['results.csv','decision_note.md','analysis.py','test_analysis.py']))
