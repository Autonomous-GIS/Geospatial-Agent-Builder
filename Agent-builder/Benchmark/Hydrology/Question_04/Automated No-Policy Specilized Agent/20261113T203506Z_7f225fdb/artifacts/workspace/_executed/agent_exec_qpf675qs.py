import os,geopandas as gpd,json,rasterio,numpy as np,fiona
from shapely.ops import transform
from pyproj import Transformer
D=os.environ['AGENT_DATA_DIR'];W=os.environ['AGENT_WORKSPACE']
pt=gpd.read_file(os.path.join(D,'conestoga_outlet.gpkg')).geometry.iloc[0]
pr=Transformer.from_crs(4326,26918,always_xy=True).transform
for f in ['watershed_boundary_a.gpkg','watershed_boundary_b.gpkg']:
 g=gpd.read_file(os.path.join(D,f)); t=g[g.huc12=='020503061107'].geometry.iloc[0];tp=transform(pr,pt);tproj=transform(pr,t)
 print(f,'point distance to target HUC12 boundary m',tproj.boundary.distance(tp),'inside',tproj.contains(tp),'invalid',sum(~g.geometry.is_valid))
print('artifact files')
for f in ['dem_basin_screen.tif','dem_basin_screen.gpkg','watershed_boundary_assessment.png','boundary_comparison_summary.json','skill_task_state.json']:
 p=os.path.join(W,f);print(f,os.path.getsize(p), ('layers='+str(fiona.listlayers(p)) if f.endswith('.gpkg') else ''))
with rasterio.open(os.path.join(W,'dem_basin_screen.tif')) as r:
 ar=r.read(1); print('basin raster',r.crs,r.res,r.nodata, np.unique(ar,return_counts=True))
print('summary comparison',json.load(open(os.path.join(W,'boundary_comparison_summary.json')))['comparison'])