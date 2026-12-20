import os,pathlib,pandas as pd
D=pd.read_csv(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'facilities_brooklyn.csv',dtype=str,keep_default_na=False)
q=D[D.facname.str.strip().eq('') | ((D.latitude.str.strip()=='0')&(D.longitude.str.strip()=='0')&D.address.str.strip().eq(''))]
print(q[['uid','facname','address','latitude','longitude','bin','bbl','datasource','geometry']].to_string(index=False))
