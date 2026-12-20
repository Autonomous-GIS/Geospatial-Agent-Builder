import geopandas as gpd, os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
for f in D.glob('*'):
 g=gpd.read_file(f); print('\n',f.name, 'n=',len(g),'crs=',g.crs,'geom=',g.geom_type.value_counts().to_dict()); print(g.dtypes.to_string()); print(g.head(3).to_string())