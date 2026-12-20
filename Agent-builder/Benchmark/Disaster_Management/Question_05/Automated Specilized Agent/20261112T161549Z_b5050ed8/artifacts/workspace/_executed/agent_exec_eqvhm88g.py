import os, geopandas as gpd
from pathlib import Path
from shapely.ops import transform, unary_union
from shapely.validation import make_valid
from pyproj import Transformer, datadir
os.environ['PROJ_DATA']=datadir.get_data_dir(); D=Path(os.environ['AGENT_DATA_DIR'])
f=gpd.read_file(D/'D02_regional.gpkg'); t=gpd.read_file(D/'lancaster_2020_population_tracts.gpkg')
a=Transformer.from_crs(4326,5070,always_xy=True); b=Transformer.from_crs(4269,5070,always_xy=True)
lan=f[f.DFIRM_ID=='42071C'].copy(); lan.geometry=lan.geometry.apply(lambda x: transform(a.transform,x if x.is_valid else make_valid(x)))
t.geometry=t.geometry.apply(lambda x: transform(b.transform,x if x.is_valid else make_valid(x)))
sfha=unary_union(lan.loc[lan.FLD_ZONE.isin(['A','AE']),'geometry'].tolist())
records=[]
for _,r in t.iterrows():
 inter=r.geometry.intersection(sfha)
 frac=inter.area/r.geometry.area if r.geometry.area else 0
 records.append((r.GEOID,int(r.P1_001N),frac,inter.area/1e6))
print('tracts any',sum(x[2]>0 for x in records),'>=1%',sum(x[2]>=.01 for x in records),'>=10%',sum(x[2]>=.1 for x in records))
print('sum area overlap km2',sum(x[3] for x in records),'union area',sfha.intersection(unary_union(t.geometry.tolist())).area/1e6)
print('top',[(x[0],round(x[2]*100,2),round(x[3],3),x[1]) for x in sorted(records,key=lambda x:x[2],reverse=True)[:10]])
print('population total',sum(x[1] for x in records),'uniform allocated estimate',round(sum(x[1]*x[2] for x in records)))
