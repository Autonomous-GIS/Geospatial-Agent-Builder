import pandas as pd,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'facilities_brooklyn.csv'); d=pd.read_csv(p,low_memory=False)
for c in ['servarea','facgroup','facdomain','optype','capacity','captype','datasource']:
 print(c, d[c].value_counts(dropna=False).head(12).to_dict())
