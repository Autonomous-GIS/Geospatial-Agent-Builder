import geopandas as gpd,pandas as pd,os
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
src=gpd.read_file(D/'roads_wa.gpkg',layer='roads',where="county_geoid = '53033'")
a=pd.read_csv(W/'audit.csv',dtype={'LINEARID':str})
s={str(x) for x in src.LINEARID}; aa=set(a.LINEARID)
print(len(s),len(aa),s==aa,'max digits',max(map(len,s)),'min',min(map(len,s)))
