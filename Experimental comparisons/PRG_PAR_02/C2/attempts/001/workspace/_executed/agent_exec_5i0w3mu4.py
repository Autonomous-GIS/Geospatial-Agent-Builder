import os,pathlib,json,numpy as np,rasterio,subprocess,sys
from rasterio.windows import from_bounds
from rasterio.warp import transform_geom
from rasterio.features import geometry_mask
from shapely.geometry import shape,mapping
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
# Independently inspect generated report/artifacts and verify grid, county mask and unchanged land-cover values.
rep=json.load(open(ws/'grid_checks.json'))
with rasterio.open(root/'landcover_pa.tif') as src, rasterio.open(ws/'centre_landcover_aligned.tif') as lc, rasterio.open(ws/'centre_elevation_aligned.tif') as ev:
 assert (lc.crs,lc.transform,lc.width,lc.height)==(ev.crs,ev.transform,ev.width,ev.height)
 gj=json.load(open(root/'counties.geojson')); feat=next(f for f in gj['features'] if f['properties']['NAME']=='Centre')
 geom=shape(transform_geom(gj['crs']['properties']['name'],lc.crs,feat['geometry'],precision=-1))
 county_mask=geometry_mask([mapping(geom)],out_shape=(lc.height,lc.width),transform=lc.transform,invert=True,all_touched=False)
 lcarr=lc.read(1,masked=True); earr=ev.read(1,masked=True)
 validlc=~np.ma.getmaskarray(lcarr); valide=~np.ma.getmaskarray(earr)
 # Determine source window matching output bounds and compare valid pixel class values.
 win=from_bounds(*lc.bounds,transform=src.transform).round_offsets().round_lengths()
 raw=src.read(1,window=win,masked=True)
 expected=raw[:lc.height,:lc.width]
 print('artifact bytes',[(p.name,p.stat().st_size) for p in [ws/'align_study_rasters.py',ws/'centre_elevation_aligned.tif',ws/'centre_landcover_aligned.tif',ws/'grid_checks.json']])
 print('geometry/mask: pixels',county_mask.sum(),'lc valid outside',np.count_nonzero(validlc&~county_mask),'elev valid outside',np.count_nonzero(valide&~county_mask),'valid unequal masks',np.count_nonzero(validlc!=valide))
 print('grid exact',lc.crs.to_string(),list(lc.transform)[:6],(lc.width,lc.height),'output nodata',lc.nodata,ev.nodata)
 print('classes',np.unique(lcarr.compressed()).tolist(),'report valid',rep['validation']['landcover_valid_pixels_output'],rep['validation']['elevation_valid_pixels'])
 print('cli help exit',subprocess.run([sys.executable,str(ws/'align_study_rasters.py'),'--help'],capture_output=True,text=True).returncode)
