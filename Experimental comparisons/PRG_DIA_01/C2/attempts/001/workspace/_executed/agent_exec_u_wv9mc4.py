import os,pathlib,pandas as pd
f=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'tiling_comparison.csv'; d=pd.read_csv(f)
print(d.isna().sum().to_dict()); print(d[d.isna().any(axis=1)].head(6).to_string(index=False))