import os,pathlib,subprocess,pandas as pd
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=subprocess.run(['python',str(w/'analysis.py')],capture_output=True,text=True)
print(p.returncode,p.stdout,p.stderr)
n=(w/'decision_note.md').read_text(); print('wordcount',len(n.split())); print(n)
print(pd.read_csv(w/'population_claim_check.csv').to_string(index=False))