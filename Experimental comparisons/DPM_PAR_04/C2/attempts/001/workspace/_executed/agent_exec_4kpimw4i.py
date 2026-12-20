import os,subprocess,sys,pandas as pd
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); p=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True)
print(p.returncode,p.stdout,p.stderr)
r=pd.read_csv(ws/'results.csv');print(r[['recorded_site_id','rounded_coordinate_keys_4dp','recorded_site_id_count_by_coordinate_key','identity_discrepancy']].to_string(index=False))
print('outputs',[(n,(ws/n).stat().st_size) for n in ['results.csv','decision_note.md','analysis.py']])