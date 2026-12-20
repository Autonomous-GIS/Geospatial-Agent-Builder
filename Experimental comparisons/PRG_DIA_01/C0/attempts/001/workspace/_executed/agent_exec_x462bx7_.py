import os,pandas as pd
w=os.environ['AGENT_WORKSPACE']
print(pd.read_csv(os.path.join(w,'tiling_comparison.csv')).to_string(index=False))
print(open(os.path.join(w,'diagnostics.md')).read())
