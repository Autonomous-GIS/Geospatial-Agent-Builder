import pandas as pd, geopandas as gpd, os, json
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
a=pd.read_csv(p/'acs_tx.csv')
print('ACS rows',len(a),'GEOID dtype',a.GEOID.dtype,'unique',a.GEOID.nunique(),'missing counts',a[['poverty_universe_est','below_poverty_est']].isna().sum().to_dict())
print(a.head(2).to_dict('records'))
print('GEOID samples',a.GEOID.astype(str).str.len().value_counts().to_dict())
g=gpd.read_file(p/'tracts_tx.gpkg', where="COUNTYFP = '453'")
print('selected',len(g), g.GEOID.head().tolist(),g.crs)
print('versions')
import geopandas, libpysal, esda, sklearn
print(geopandas.__version__,libpysal.__version__,esda.__version__,sklearn.__version__)