import os,pandas as pd
W=os.environ['AGENT_WORKSPACE']
print(pd.read_csv(W+'/results.csv').to_string(index=False))
print(open(W+'/analysis.py').read().splitlines()[29:48])