import os
os.environ['PROJ_LIB']='/bigdata/s0/abk6234/conda_envs/gis_skill_builder/share/proj'
import geopandas as gpd,pandas as pd
from shapely import wkt
D=os.environ['AGENT_DATA_DIR'];df=pd.read_csv(D+'/facilities_brooklyn.csv',low_memory=False); nta=gpd.read_file(D+'/nta_brooklyn.gpkg')
p=gpd.GeoDataFrame([{'uid':df.uid[i],'nta_src':df.nta2020[i],'geometry':wkt.loads(s)} for i,s in enumerate(df.geometry) if pd.notna(s)],geometry='geometry',crs='EPSG:2263').to_crs('EPSG:4326')
j=gpd.sjoin(p,nta[['nta2020','ntaname','geometry']],how='left',predicate='within')
print('unmatched',int(j.nta2020.isna().sum()),'src null',int(j.nta_src.isna().sum()),'matches',int((j.nta_src==j.nta2020).sum()),'mismatch',int((j.nta_src!=j.nta2020).sum()))
print(j[j.nta2020.isna()][['uid','nta_src']].head(10).to_dict('records'))
print(j[(j.nta2020.notna()) & (j.nta_src!=j.nta2020)][['uid','nta_src','nta2020','ntaname']].head(10).to_dict('records'))
