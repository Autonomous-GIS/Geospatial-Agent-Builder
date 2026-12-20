import os,json,csv,numpy as np,rasterio
from rasterio.features import geometry_window,rasterize
from shapely.geometry import shape,mapping
from shapely.ops import transform as shp_transform
from pyproj import Transformer
inp=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
d=json.load(open(os.path.join(inp,'counties.geojson')))
features={f['properties']['NAME']:f for f in d['features'] if f['properties']['NAME'] in ['Miami-Dade','Broward','Palm Beach']}
rows=[]
with rasterio.open(os.path.join(inp,'landcover_fl.tif')) as src:
    transformer=Transformer.from_crs('OGC:CRS84',src.crs,always_xy=True).transform
    for name in ['Miami-Dade','Broward','Palm Beach']:
        f=features[name]; props=f['properties']; geom=shp_transform(transformer,shape(f['geometry']))
        window=geometry_window(src,[mapping(geom)]).round_offsets().round_lengths()
        a=src.read(1,window=window); transform=src.window_transform(window)
        mask=rasterize([(mapping(geom),1)],out_shape=a.shape,transform=transform,fill=0,dtype='uint8').astype(bool)
        values=a[mask]
        developed_count=int(np.isin(values,[21,22,23,24]).sum())
        developed_km2=developed_count*abs(src.transform.a*src.transform.e)/1e6
        county_land_km2=float(props['CENSUSAREA'])*2.589988110336
        rows.append({'county':name,'geoid':props['GEOID'],'developed_area_km2':developed_km2,'county_land_area_km2':county_land_km2,'developed_share_pct':developed_km2/county_land_km2*100})
path=os.path.join(out,'county_developed_share.csv')
with open(path,'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]))
    w.writeheader()
    for r in rows: w.writerow({k:(round(v,2) if isinstance(v,float) else v) for k,v in r.items()})
methods='''# Methods: developed-land share by county

## Measure
For each county, developed-land extent is the estimated area in land-cover classes 21–24 divided by Census county land area. The share is reported as a percent. Class values 21 (developed open space), 22 (low intensity), 23 (medium intensity), and 24 (high intensity) are interpreted using the standard NLCD land-cover scheme; the supplied raster has no accompanying class legend or year metadata, so this interpretation is an assumption.

## Processing
- Inputs: `landcover_fl.tif` and `counties.geojson` from the supplied data directory.
- Selected Miami-Dade (GEOID 12086), Broward (12011), and Palm Beach (12099) county polygons.
- Reprojected county geometries from CRS84 to the raster's NAD83 / Conus Albers equal-area CRS (EPSG:5070). The raster has 30 m square cells (900 m² each), making cell-count area estimates comparable across counties.
- Included raster-cell centers falling inside each county polygon (standard center-based rasterization; boundary cells are not expanded with an all-touched rule). Summed cells coded 21–24 and multiplied by 900 m². Raster nodata (0) is excluded.
- Denominator is the county `CENSUSAREA` attribute in square miles, converted to km² (1 sq mi = 2.589988110336 km²). This is a land-area denominator rather than total polygon area including water. Share = developed area / county land area × 100.

The resulting areas are raster estimates; differences from official land area and treatment of boundary cells can affect the reported share. Results describe the supplied raster only, not necessarily current conditions.
'''
open(os.path.join(out,'methods.md'),'w').write(methods)
print(open(path).read()); print('created',path,os.path.getsize(path),os.path.join(out,'methods.md'),os.path.getsize(os.path.join(out,'methods.md')))