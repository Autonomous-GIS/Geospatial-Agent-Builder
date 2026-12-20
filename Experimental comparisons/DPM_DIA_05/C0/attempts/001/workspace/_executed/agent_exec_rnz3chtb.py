import geopandas as gpd,os,numpy as np
from shapely.geometry import shape
import fiona
ws=os.environ['AGENT_WORKSPACE'];g=gpd.read_file(ws+'/roads_reviewed.gpkg'); withx=None
with fiona.open(os.environ['AGENT_DATA_DIR']+'/counties.geojson') as s: b=shape(next(f['geometry'] for f in s if f['properties']['GEOID']=='53033'))
bm=gpd.GeoSeries([b],crs=4326).to_crs(32610).iloc[0]; gm=g.to_crs(32610)
outs=[x.difference(bm).length for x in gm.geometry]
a=np.array(outs);print(np.quantile(a[a>0],[0,.5,.9,.99,1]),(a>1e-3).sum(),(a>0.01).sum(),(a>.1).sum(),a.sum())
