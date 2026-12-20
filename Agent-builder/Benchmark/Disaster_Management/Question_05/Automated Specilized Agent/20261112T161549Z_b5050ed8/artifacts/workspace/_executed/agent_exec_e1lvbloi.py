import os, geopandas as gpd
from pathlib import Path
from shapely.ops import transform, unary_union
from shapely.validation import make_valid
from pyproj import Transformer, datadir
# use pyproj's bundled database path explicitly
os.environ['PROJ_DATA']=datadir.get_data_dir()
D=Path(os.environ['AGENT_DATA_DIR'])
f=gpd.read_file(D/'D02_regional.gpkg'); t=gpd.read_file(D/'lancaster_2020_population_tracts.gpkg')
trf=Transformer.from_crs('EPSG:4326','EPSG:5070',always_xy=True)
trt=Transformer.from_crs('EPSG:4269','EPSG:5070',always_xy=True)
def proj(geom, fn): return transform(fn.transform, geom)
# polygon repair then project
lan=f[f.DFIRM_ID=='42071C'].copy()
lan['geometry']=lan.geometry.apply(lambda x: proj(x if x.is_valid else make_valid(x),trf))
t['geometry']=t.geometry.apply(lambda x: proj(x if x.is_valid else make_valid(x),trt))
sfha=unary_union(lan.loc[lan.FLD_ZONE.isin(['A','AE']),'geometry'].tolist())
tract_union=unary_union(t.geometry.tolist())
intersected=[]; pct=[]
for _,r in t.iterrows():
 a=r.geometry.intersection(sfha).area/1e6
 pct.append(a/r.geometry.area if r.geometry.area else 0)
 intersected.append(a)
print('A/AE area in Lancaster total km2',lan.loc[lan.FLD_ZONE.isin(['A','AE']),'geometry'].apply(lambda x:x.area).sum()/1e6)
print('A/AE union all mapped Lancaster km2',sfha.area/1e6)
print('in tract union km2',sfha.intersection(tract_union).area/1e6)
print('tract area km2',tract_union.area/1e6)
print('count positive',sum(a>0 for a in intersected),'1pct',sum(x>=.01 for x in pct),'10pct',sum(x>=.1 for x in pct))
print('top percents',sorted(pct,reverse=True)[:5])
print('tract geometries valid',t.geometry.is_valid.sum(),len(t))
