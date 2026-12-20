import geopandas as gpd, rasterio, numpy as np, os
from pathlib import Path
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds
from shapely.geometry import mapping
from pyproj import CRS
D=Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(D/'counties.geojson')
co=g[g.NAME.eq('Coconino')].copy();print('n',len(co),co[['GEOID','NAME','CENSUSAREA']].to_dict('records'))
with rasterio.open(D/'landcover_az.tif') as s:
 co=co.to_crs(s.crs); geom=co.geometry.union_all()
 win=from_bounds(*geom.bounds,transform=s.transform).round_offsets().round_lengths()
 win=win.intersection(rasterio.windows.Window(0,0,s.width,s.height))
 print('window',win)
 a=s.read(1,window=win)
 trans=s.window_transform(win)
 mask=geometry_mask([mapping(geom)],out_shape=a.shape,transform=trans,invert=True,all_touched=False)
 vals=a[mask]
 valid=vals!=0
 developed=np.isin(vals,[21,22,23,24])
 water=vals==11
 print('county pixels',len(vals),'valid',valid.sum(),'water',water.sum(),'nonwater', (valid&~water).sum(),'dev',developed.sum())
 print('all pct',100*developed.sum()/valid.sum(),'nonwater pct',100*developed.sum()/(valid&~water).sum(),'diff pp',100*developed.sum()/(valid&~water).sum()-100*developed.sum()/valid.sum())
 print('areas km2',valid.sum()*.0009, (valid&~water).sum()*.0009, developed.sum()*.0009,water.sum()*.0009)
 print('classes',dict(zip(*np.unique(vals[valid],return_counts=True))))