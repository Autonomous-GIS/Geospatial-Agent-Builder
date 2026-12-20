import os
# repair PROJ runtime path for this environment
os.environ['PROJ_LIB']='/bigdata/s0/abk6234/conda_envs/gis_skill_builder/share/proj'
import geopandas as gpd, pandas as pd
from shapely import wkt
D=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(D+'/facilities_brooklyn.csv',low_memory=False); nta=gpd.read_file(D+'/nta_brooklyn.gpkg')
p=gpd.GeoDataFrame([{'uid':df.uid[i],'nta_src':df.nta2020[i],'geometry':wkt.loads(s)} for i,s in enumerate(df.geometry) if pd.notna(s)],geometry='geometry',crs='EPSG:2263').to_crs('EPSG:4326')
n=nta[['nta2020','ntaname','geometry']].copy()
print(p.crs,nta.crs,len(p),nta.columns.tolist())
j=gpd.sjoin(p,n,how='left',predicate='within'); print(j.columns.tolist(),len(j)); print(j.head(2).to_string())
