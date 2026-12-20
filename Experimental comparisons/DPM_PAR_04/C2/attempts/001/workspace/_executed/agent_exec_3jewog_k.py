import os,pandas as pd
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); r=pd.read_csv(ws/'results.csv',dtype=str).fillna('')
print(r.to_string(index=False)); print('rows',len(r),'words script note pending')
# check all dates/units/exact coords quality and output file list
