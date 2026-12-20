import geopandas as gpd, os, json
from shapely.ops import unary_union
from shapely.geometry import Point
from pyproj import Transformer
base=os.environ['AGENT_DATA_DIR']
files={f.split('.')[0]:os.path.join(base,f) for f in os.listdir(base)}
fp=gpd.read_file(files['ida_2021_lancaster_footprint']).to_crs(5070)
sens=gpd.read_file(files['ida_boundary_sensitivity']).to_crs(5070)
tracts=gpd.read_file(files['lancaster_2020_population_tracts']).to_crs(5070)
sch=gpd.read_file(files['schools_lancaster_2021']).to_crs(5070)
# dissolve and union geometries
G={'reconstructed':unary_union(fp.geometry),'sensitivity':unary_union(sens.geometry)}
print('areas km2', {k:v.area/1e6 for k,v in G.items()})
print('symmetric diff km2',G['reconstructed'].symmetric_difference(G['sensitivity']).area/1e6)
print('overlap / footprint',G['reconstructed'].intersection(G['sensitivity']).area/G['reconstructed'].area)
# use projected area ratio tract population, clean numeric
tracts['pop']=tracts.P1_001N.astype(int)
res={}
for k,g in G.items():
 intersections=tracts.geometry.intersection(g)
 fractions=intersections.area/tracts.geometry.area
 estimated=(fractions*tracts.pop).sum()
 rows=[]
 for ix,frac in fractions.items():
  if frac>0: rows.append({'GEOID':tracts.iloc[ix].GEOID,'NAME':tracts.iloc[ix].NAME_y,'pop':int(tracts.iloc[ix].pop),'fraction':frac,'estimated':frac*tracts.iloc[ix].pop})
 hits=sch.geometry.intersects(g)
 res[k]={'population_est':estimated,'tracts_intersected':int((fractions>0).sum()),'tract_population_sum_whole_tracts':int(tracts.loc[fractions>0,'pop'].sum()),'schools':int(hits.sum()),'school_names':sch.loc[hits,'NAME'].tolist(),'tract_rows':rows}
print('results summary', {k:{kk:vv for kk,vv in r.items() if kk!='tract_rows' and kk!='school_names'} for k,r in res.items()})
print('tracts', {k:[(x['NAME'],x['pop'],round(x['fraction'],5),round(x['estimated'],1)) for x in v['tract_rows']] for k,v in res.items()})
print('schools', {k:v['school_names'] for k,v in res.items()})
