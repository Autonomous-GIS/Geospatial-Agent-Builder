import os, runpy
runpy.run_path(os.environ['AGENT_WORKSPACE']+'/analysis.py',run_name='__main__')
import pandas as pd
print(pd.read_csv(os.environ['AGENT_WORKSPACE']+'/validation.csv')[['check','status','count','denominator']].to_string(index=False))