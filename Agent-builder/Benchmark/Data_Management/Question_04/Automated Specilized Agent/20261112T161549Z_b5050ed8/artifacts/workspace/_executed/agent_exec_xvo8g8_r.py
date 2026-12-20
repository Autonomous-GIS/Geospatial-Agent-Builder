import os,pathlib,pandas as pd
D=pd.read_csv(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'facilities_brooklyn.csv',dtype=str,keep_default_na=False)
print(D[D.facname.str.strip().eq('')][['uid','facname','address','city','latitude','longitude','bin','bbl','datasource']].to_string(index=False))
