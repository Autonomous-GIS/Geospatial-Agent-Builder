import runpy,os
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); runpy.run_path(str(ws/'analysis.py'),run_name='__main__')
import pandas as pd
n=(ws/'decision_note.md').read_text(); d=pd.read_csv(ws/'results.csv')
print('wordcount',len(n.split()),'rows',len(d),'minmax',d.nearest_open_wa_distance_km.min(),d.nearest_open_wa_distance_km.max())
print('files',[(x.name,x.stat().st_size) for x in [ws/'results.csv',ws/'decision_note.md',ws/'analysis.py']])
