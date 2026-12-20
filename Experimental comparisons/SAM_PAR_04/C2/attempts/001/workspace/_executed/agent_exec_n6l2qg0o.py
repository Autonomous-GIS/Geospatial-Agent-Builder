import os,pathlib,pandas as pd, geopandas as gpd, pyogrio
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(root/'hospitals.csv')
x=h[(h.state=='PA') & (h.county.str.casefold()=='centre')]
print(x.to_string(index=False)); print('matches',len(x),'open',sum(x.status=='OPEN'))
print(pyogrio.read_info(root/'roads_pa.gpkg',layer='roads'))
