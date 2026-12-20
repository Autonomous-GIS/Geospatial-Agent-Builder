import os,pathlib,json,numpy as np,rasterio
from rasterio.windows import Window
from shapely.geometry import shape
from shapely.ops import transform as shp_transform
from pyproj import Transformer
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
meta=json.loads((ws/'grid_metadata.json').read_text())
with rasterio.open(ws/'miami_elevation.tif') as e, rasterio.open(ws/'miami_landcover.tif') as l, rasterio.open(root/'landcover_fl.tif') as src:
 assert (e.crs==l.crs and e.transform==l.transform and e.width==l.width and e.height==l.height and e.bounds==l.bounds)
 assert meta['grid']['width']==e.width and meta['grid']['height']==e.height and meta['grid']['transform']==list(e.transform)
 em=e.read(1); lm=l.read(1); ev=e.read_masks(1)>0; lv=l.read_masks(1)>0
 assert np.array_equal(ev,lv) and np.all(em[~ev]==e.nodata) and np.all(lm[~lv]==l.nodata)
 assert np.isfinite(em[ev]).all()
 # Reconstruct expected cropped source class array; source-grid crop values must be unchanged inside valid mask.
 feat=next(f for f in json.load(open(root/'counties.geojson'))['features'] if f['properties']['GEOID']=='12086')
 g=shp_transform(Transformer.from_crs('OGC:CRS84','EPSG:5070',always_xy=True).transform,shape(feat['geometry']))
 w=rasterio.windows.from_bounds(*g.bounds,transform=src.transform)
 c0=int(np.floor(w.col_off)); r0=int(np.floor(w.row_off)); c1=int(np.ceil(w.col_off+w.width)); r1=int(np.ceil(w.row_off+w.height))
 assert (c1-c0,r1-r0)==(l.width,l.height)
 original=src.read(1,window=Window(c0,r0,c1-c0,r1-r0))
 assert np.array_equal(lm[lv],original[lv])
 assert meta['joint_valid_pixels']==int(ev.sum())==meta['rasters']['miami_landcover.tif']['valid_pixels']==meta['rasters']['miami_elevation.tif']['valid_pixels']
 print('FINAL AUDIT PASS', {'grid':(l.width,l.height),'valid_cells':int(lv.sum()),'elevation_range':[float(em[ev].min()),float(em[ev].max())], 'landcover_codes':np.unique(lm[lv]).tolist(),'outputs':[str(ws/n) for n in ['miami_elevation.tif','miami_landcover.tif','grid_metadata.json']]})
