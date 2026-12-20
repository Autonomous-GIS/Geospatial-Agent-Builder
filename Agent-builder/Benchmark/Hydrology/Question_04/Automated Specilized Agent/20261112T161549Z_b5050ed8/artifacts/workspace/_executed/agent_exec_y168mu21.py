import os, geopandas as gpd, numpy as np
from shapely.ops import unary_union
base=os.environ['AGENT_DATA_DIR']; a=gpd.read_file(base+'/watershed_boundary_a.gpkg'); b=gpd.read_file(base+'/watershed_boundary_b.gpkg'); p=gpd.read_file(base+'/conestoga_outlet.gpkg')
print('outlet:', p.crs,p.geometry.iloc[0].geom_type,p.geometry.iloc[0].wkt,p.drop(columns='geometry').to_dict('records'))
for label,x in [('A',a),('B',b)]:
 x=x.to_crs(5070); q=p.to_crs(5070).geometry.iloc[0]
 print(label,'outlet covered',x.geometry.covers(q).sum(),'containing:',x.loc[x.geometry.covers(q),['objectid','huc8','name','areaacres','areasqkm','source_layer']].to_dict('records'))
 print('rows source layers',x.source_layer.value_counts().to_dict(),'dates',x.loaddate.value_counts().to_dict())
 print('area sum feature sqkm attr',x.areasqkm.sum(),'geom union km2',unary_union(x.geometry).area/1e6)
# match by objectid/huc id name, differences in shared projections
for key in ['objectid']:
 aa=a.set_index(key); bb=b.set_index(key); print('same ids?',set(aa.index)==set(bb.index))
 xx=[]
 for i in sorted(set(aa.index)&set(bb.index)):
  ga=aa.loc[i].geometry; gb=bb.loc[i].geometry
  if not ga.equals(gb):
   arA=gpd.GeoSeries([ga],crs=a.crs).to_crs(5070).area.iloc[0]/1e6; arB=gpd.GeoSeries([gb],crs=b.crs).to_crs(5070).area.iloc[0]/1e6
   g1=gpd.GeoSeries([ga],crs=a.crs).to_crs(5070).iloc[0]; g2=gpd.GeoSeries([gb],crs=b.crs).to_crs(5070).iloc[0]
   inter=g1.intersection(g2).area/1e6; union=g1.union(g2).area/1e6
   xx.append((i,aa.loc[i].get('huc8'),aa.loc[i].get('name'),arA,arB,(arB-arA),g1.symmetric_difference(g2).area/1e6,inter/union))
 print('different geom count',len(xx),'records (id,huc,name,A_km2,B_km2,delta,symdiff,IoU)')
 for z in xx[:30]:print(z)
# file hashes/provenance
import hashlib
for n in ['watershed_boundary_a.gpkg','watershed_boundary_b.gpkg']:
 f=base+'/'+n; print(n,os.path.getsize(f),hashlib.md5(open(f,'rb').read()).hexdigest())