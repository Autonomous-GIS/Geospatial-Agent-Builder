import os,json
from pathlib import Path
import pandas as pd, geopandas as gpd, rasterio
from PIL import Image
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
# Final artifact and content checks
files=['centre_poverty_map.png','centre_developed_map.png','mapped_values.csv','design_note.txt']
assert all((w/f).is_file() and (w/f).stat().st_size>0 for f in files)
a=Image.open(w/'centre_poverty_map.png'); b=Image.open(w/'centre_developed_map.png')
print('PNG',a.size,b.size); assert a.size==b.size
v=pd.read_csv(w/'mapped_values.csv',dtype={'GEOID':str}); assert len(v)==41 and v.GEOID.nunique()==41
print('CSV rows',len(v),'missing poverty rate',v.poverty_rate_pct.isna().sum(),'developed missing',v.developed_land_share_pct.isna().sum())
print('poverty stats',v.poverty_rate_pct.min(),v.poverty_rate_pct.median(),v.poverty_rate_pct.max(),'n20',v.loc[v.tract_name=='121','poverty_universe_est'].tolist())
print('developed stats',v.developed_land_share_pct.min(),v.developed_land_share_pct.median(),v.developed_land_share_pct.max())
state={
 'objective':'Create coordinated Centre County, PA tract maps of estimated poverty rate and developed-land share; deliver two PNGs, mapped_values.csv, and design note.',
 'definitions':{
  'spatial_support':'41 census tracts, Centre County (state FIPS 42, county FIPS 027); tract key = 11-digit GEOID.',
  'poverty':'100 * below_poverty_est / poverty_universe_est; nonpositive or missing denominator maps as missing, not zero.',
  'developed_share':'100 * valid raster pixel centers with land-cover codes 21-24 / all valid raster pixel centers inside tract; 30 m cells, 900 m2 per pixel.'},
 'selected_method':'One-to-one GEOID join of local poverty estimates and tract geometries; reproject tracts to land-cover raster CRS, summarize 30 m class cells by center-in-polygon; coordinated separate sequential choropleths, same EPSG:5070 frame/extent and 0-100% linear numeric range, but distinct palettes and legends.',
 'inputs':[
  {'path':'acs_pa.csv','provenance':'local supplied file','fields':['GEOID','below_poverty_est','poverty_universe_est'],'date_or_vintage':'not specified in file','units':'estimated counts'},
  {'path':'tracts_pa.gpkg','provenance':'local supplied file','key':'GEOID','source_crs':'EPSG:4326','date_or_vintage':'not specified in file'},
  {'path':'landcover_pa.tif','provenance':'local supplied file','crs':'EPSG:5070','resolution_m':30,'nodata':0,'date_or_vintage':'not specified in metadata','interpretation':'codes 21-24 interpreted as developed; raster source/product not independently verified'}],
 'verified_evidence_and_artifacts':{f:str(w/f) for f in files},
 'completed_operations':['Validated 41 unique tract GEOIDs and exact one-to-one join to poverty estimates.','Validated nonempty valid tract geometries; transformed from EPSG:4326 to EPSG:5070.','Computed poverty rates from input numerator/denominator; preserved denominator-zero tract as missing.','Counted valid and developed 30 m raster cells within each tract; computed pixel-count share and area/coverage diagnostics.','Generated maps with consistent extent, CRS, layout and 0-100% normalization; inspected both rendered images.','Saved 41-row mapped values table and design note.'],
 'validation':{'tract_count':41,'unique_GEOID':int(v.GEOID.nunique()),'poverty_missing':int(v.poverty_rate_pct.isna().sum()),'developed_missing':int(v.developed_land_share_pct.isna().sum()),'map_dimensions_px':list(a.size),'valid_pixel_area_vs_ALAND_pct_range':[round(float(v.valid_landcover_area_vs_tract_land_pct.min()),3),round(float(v.valid_landcover_area_vs_tract_land_pct.max()),3)]},
 'unresolved_assumptions':['Poverty estimate vintage, ACS release, uncertainty and lineage are unavailable in supplied CSV.','Land-cover raster source/year/class legend and accuracy are not specified; code interpretation 21-24 follows familiar land-cover class codes but is not independently verified.','Pixel center inclusion and count-based area estimate approximate tract land-cover composition; mixed cells and denominators limit interpretation.','Poverty tract 121 denominator n=20 gives a denominator-sensitive 100% estimate; tract 112.02 denominator is zero.'],
 'next_action':'No pending processing; deliver files and disclose source vintage/uncertainty limitations.'}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('state written; final files',[(f,(w/f).stat().st_size) for f in files+['skill_task_state.json']])