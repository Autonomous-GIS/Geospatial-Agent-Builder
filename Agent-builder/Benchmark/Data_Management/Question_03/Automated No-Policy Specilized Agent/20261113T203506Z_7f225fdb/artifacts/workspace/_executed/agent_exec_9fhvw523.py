import os
os.environ['PROJ_LIB']='/bigdata/s0/abk6234/conda_envs/gis_skill_builder/share/proj'
import geopandas as gpd,pandas as pd
from shapely import wkt
D=os.environ['AGENT_DATA_DIR'];df=pd.read_csv(D+'/facilities_brooklyn.csv',low_memory=False);nta=gpd.read_file(D+'/nta_brooklyn.gpkg')
p=gpd.GeoDataFrame([{'row':i,'uid':df.uid[i],'nta_src':df.nta2020[i],'geometry':wkt.loads(s)} for i,s in enumerate(df.geometry) if pd.notna(s)],geometry='geometry',crs=2263).to_crs(4326)
n=nta[['nta2020','ntaname','geometry']]
j=gpd.sjoin(p,n,how='left',predicate='within')
print('n matches with source code')
print(j.groupby(['nta_src','nta2020'],dropna=False).size().sort_values(ascending=False).head(15).to_string())
print('statuses',pd.Series(['outside' if pd.isna(r.nta2020) else 'srcnull' if pd.isna(r.nta_src) else 'equal' if r.nta_src==r.nta2020 else 'diff' for r in j.itertuples()]).value_counts().to_dict())
print('outside source distribution',j[j.nta2020.isna()].nta_src.value_counts(dropna=False).head(12).to_dict())
print('mismatch distributions',j[j.nta2020.notna() & (j.nta_src!=j.nta2020)].groupby(['nta_src','nta2020']).size().sort_values(ascending=False).head(15).to_dict())
# Any geometry outside Brooklyn city boundary? NTA extent is a proxy only.
