# Recreate masks for exact gap breakdown and write reporting artifacts.
import os,json,math
from pathlib import Path
import numpy as np,rasterio
from rasterio.windows import from_bounds,Window
from rasterio.features import rasterize
from rasterio.enums import Resampling
from rasterio.vrt import WarpedVRT
from shapely.geometry import shape,mapping
from shapely.ops import transform as st
from pyproj import Transformer
root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
fc=json.load(open(root/'counties.geojson')); feat=next(x for x in fc['features'] if x['properties'].get('GEOID')=='04005'); county=shape(feat['geometry'])
with rasterio.open(root/'landcover_az.tif') as lc, rasterio.open(root/'elevation_az.tif') as el:
 cp=st(Transformer.from_crs('EPSG:4326',lc.crs,always_xy=True).transform,county)
 raw=from_bounds(*cp.bounds,transform=lc.transform); r0=max(0,math.floor(raw.row_off)); c0=max(0,math.floor(raw.col_off)); r1=min(lc.height,math.ceil(raw.row_off+raw.height)); c1=min(lc.width,math.ceil(raw.col_off+raw.width)); win=Window(c0,r0,c1-c0,r1-r0); tr=lc.window_transform(win)
 cm=rasterize([(mapping(cp),1)],out_shape=(int(win.height),int(win.width)),transform=tr,fill=0,dtype='uint8')>0
 lm=lc.read_masks(1,window=win)>0
 with WarpedVRT(el,crs=lc.crs,transform=lc.transform,width=lc.width,height=lc.height,resampling=Resampling.nearest,src_nodata=el.nodata,nodata=0) as v: em=v.read_masks(1,window=win)>0
 n=int(cm.sum()); nl=int((cm&lm).sum()); ne=int((cm&em).sum()); nj=int((cm&lm&em).sum())
 bothbad=int((cm&~lm&~em).sum()); lcbad=int((cm&~lm&em).sum()); elbad=int((cm&lm&~em).sum()); anybad=n-nj
 pa=abs(lc.transform.a*lc.transform.e); ja=nj*pa; cellcounty=n*pa; vectarea=cp.area
 def m2_area(x): return {'square_metres':round(x,2),'square_kilometres':round(x/1e6,4),'square_miles':round(x/2589988.110336,4)}
 report={
 'title':'Joint elevation and land-cover coverage in Coconino County, Arizona',
 'county':{'name':'Coconino County','state':'Arizona','geoid':'04005','source':'counties.geojson'},
 'inputs':{
  'land_cover':{'file':'landcover_az.tif','crs':'EPSG:5070','resolution_metres':[30,30],'validity':'source raster mask / NoData (0)'},
  'elevation':{'file':'elevation_az.tif','crs':'EPSG:4269','resolution_degrees':[1/3600,1/3600],'validity':'source raster mask / NoData (-9999)'}},
 'analysis':{'joint_coverage_definition':'County pixel-center mask AND valid land-cover cell AND valid elevation cell after nearest-neighbor alignment of the elevation validity mask to the land-cover grid.','output_raster':'joint_coverage.tif','grid':'Land-cover grid, EPSG:5070, 30 m square pixels; cropped to the county bounding window.','county_rasterization':'Pixel-center inclusion (all_touched=false).','elevation_mask_alignment':'Nearest-neighbor; only the validity mask was warped, not elevation values.'},
 'coverage':{
  'county_vector_area_epsg5070':m2_area(vectarea),
  'county_grid_cells':n,
  'county_grid_cell_area':m2_area(cellcounty),
  'land_cover_valid_cells_in_county':nl,
  'land_cover_valid_pct_of_county_grid_cells':round(100*nl/n,6),
  'elevation_valid_cells_in_county':ne,
  'elevation_valid_pct_of_county_grid_cells':round(100*ne/n,6),
  'joint_valid_cells':nj,
  'joint_valid_pct_of_county_grid_cells':round(100*nj/n,6),
  'joint_covered_area_cell_count_estimate':m2_area(ja),
  'county_cells_without_joint_coverage':anybad,
  'county_area_without_joint_coverage_cell_estimate':m2_area(anybad*pa),
  'gap_breakdown_cells':{'both_inputs_invalid':bothbad,'land_cover_only_invalid':lcbad,'elevation_only_invalid':elbad}
 },
 'limits':['Coverage is a 30 m grid-cell estimate, not a survey-grade area measurement; boundary cells are classified by their centers.','Elevation coverage is assessed by nearest-neighbor reprojection of its validity mask to the land-cover grid; this raster does not contain resampled elevation values.','Geographic coverage alone does not establish thematic accuracy, vertical accuracy, data currency, class compatibility, or suitability for a specific model.']
 }
with open(out/'coconino_joint_coverage.json','w') as f: json.dump(report,f,indent=2); f.write('\n')
md=f'''# Fitness for use: Coconino County joint raster coverage

## Finding

The supplied elevation and land-cover rasters jointly represent **{nj:,} of {n:,} county grid cells** on the land-cover grid ({100*nj/n:.4f}%). This corresponds to an estimated **{ja/1e6:,.3f} km² ({ja/2589988.110336:,.2f} mi²)** of jointly covered 30 m cells. The center-in-polygon county grid area is {cellcounty/1e6:,.3f} km²; the projected county polygon area is {vectarea/1e6:,.3f} km². The cell-based area is an estimate, not a replacement for the vector area.

There are **{anybad:,} county cells ({100*anybad/n:.4f}%)** without valid data in both inputs combined (about {anybad*pa/1e6:.3f} km² by cell area). Individually, land cover is valid in {nl:,} cells ({100*nl/n:.4f}%) and elevation in {ne:,} cells ({100*ne/n:.4f}%). The small shortfall is therefore localized missing coverage, not a major county-wide extent mismatch.

## Deliverable raster

`joint_coverage.tif` is a single-band, 0/1 GeoTIFF on the land-cover raster's **EPSG:5070, 30 m** grid, cropped to the Coconino County bounding window. **1** means the pixel center lies inside Coconino County and both source rasters are valid at the aligned cell; **0** means outside the county or not jointly valid. It has no NoData value, so zeros are explicit non-coverage. The elevation raster's validity mask was warped to this grid using nearest-neighbor; elevation values themselves were not resampled or included in this output.

## Fitness and cautions

- **Good for geographic screening / common-footprint masking:** the overlap is nearly county-wide, and the output can consistently exclude cells lacking either input.
- **Not sufficient by itself for quantitative joint analysis:** use a common grid and resample the elevation values with a method suited to the analysis (usually bilinear for continuous elevation; nearest-neighbor is appropriate for categorical land cover). Apply the joint mask after alignment and inspect the small gaps, especially if a model is sensitive to edge locations.
- County membership is rasterized using pixel-center inclusion. Thus boundary cells are approximate, and area totals depend on the 30 m grid.
- This is a **coverage** assessment only. The available inputs do not establish land-cover class definitions/date or elevation vertical datum, accuracy, and currency; confirm those metadata and analytical compatibility before drawing substantive conclusions.

## Method

The Coconino feature (`GEOID` 04005) in `counties.geojson` was projected from CRS84 to EPSG:5070. The county polygon was rasterized on the land-cover grid. Valid-data masks were taken from each source's raster mask/NoData metadata; the elevation validity mask was nearest-neighbor aligned to the land-cover grid, and the masks were intersected within the county. Full counts and machine-readable details are in `coconino_joint_coverage.json`.
'''
(out/'fitness_for_use.md').write_text(md)
print(json.dumps({'county_cells':n,'landcover_valid':nl,'elevation_valid':ne,'joint':nj,'joint_pct':100*nj/n,'gap':anybad,'both_bad':bothbad,'lc_only_bad':lcbad,'elev_only_bad':elbad,'joint_area_km2':ja/1e6,'county_vector_km2':vectarea/1e6},indent=2))
print('files',[(f.name,f.stat().st_size) for f in [out/'coconino_joint_coverage.json',out/'joint_coverage.tif',out/'fitness_for_use.md']])