import os, csv
from pathlib import Path
import geopandas as gpd, rasterio, numpy as np
from rasterio.windows import from_bounds
from rasterio.features import geometry_mask
root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
counties=gpd.read_file(root/'counties.geojson')
selected=counties[(counties['STATEFP'].astype(str)=='12') & counties['NAME'].isin(['Miami-Dade','Broward','Palm Beach'])].copy()
assert len(selected)==3, f'Expected exactly 3 counties, found {len(selected)}'
rows=[]
with rasterio.open(root/'landcover_fl.tif') as src:
    assert src.crs is not None and src.crs.to_epsg()==5070
    assert src.res==(30.0,30.0)
    projected=selected.to_crs(src.crs)
    for _,county in projected.iterrows():
        win=from_bounds(*county.geometry.bounds,transform=src.transform).round_offsets().round_lengths()
        win=win.intersection(rasterio.windows.Window(0,0,src.width,src.height))
        band=src.read(1,window=win)
        inside=geometry_mask([county.geometry.__geo_interface__],out_shape=band.shape,
                             transform=src.window_transform(win),invert=True,all_touched=False)
        vals=band[inside]
        valid=vals!=src.nodata if src.nodata is not None else np.ones(vals.shape,dtype=bool)
        developed=valid & np.isin(vals,[21,22,23,24])
        pix_count=int(developed.sum())
        area_km2=pix_count*900/1_000_000
        land_sqmi=float(county['CENSUSAREA'])
        land_km2=land_sqmi*2.589988110336
        share=100*area_km2/land_km2
        rows.append({'county':county['NAME'],'geoid':str(county['GEOID']),
                     'developed_pixel_count':pix_count,'developed_area_km2':area_km2,
                     'county_land_area_km2':land_km2,'developed_share_pct':share})
rows.sort(key=lambda r:['Miami-Dade','Broward','Palm Beach'].index(r['county']))
csv_path=out/'county_developed_share.csv'
with csv_path.open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=['county','geoid','developed_pixel_count','developed_area_km2','county_land_area_km2','developed_share_pct'])
    writer.writeheader()
    for r in rows:
        writer.writerow({'county':r['county'],'geoid':r['geoid'],'developed_pixel_count':r['developed_pixel_count'],
                         'developed_area_km2':f"{r['developed_area_km2']:.1f}",
                         'county_land_area_km2':f"{r['county_land_area_km2']:.1f}",
                         'developed_share_pct':f"{r['developed_share_pct']:.1f}"})
methods='''# County developed-land comparison: methods

**Measure.** Developed land is the mapped area in land-cover codes 21, 22, 23, and 24 (developed open space; low-, medium-, and high-intensity development in the standard NLCD code scheme). The supplied raster has no descriptive/year metadata beyond its filename, CRS, and raster properties, so its exact product/version and observation date cannot be confirmed; results should not be interpreted as a dated estimate.

**Geography and denominator.** Selected Florida county polygons by `STATEFP=12` and county name from `counties.geojson`. The denominator is each polygon's supplied `CENSUSAREA` field, treated as land area in square miles and converted to km² (1 mi² = 2.589988110336 km²); thus the share is developed raster area divided by county land area, not total county area including water.

**Calculation.** The land-cover raster is categorical, 30 m, in EPSG:5070 (an equal-area CRS; 900 m² per cell). County geometries were reprojected to that CRS. Cells were assigned to a county using pixel-center inclusion (`all_touched=False`); valid cells with codes 21–24 were counted, and count × 900 m² gives developed area. Nodata was excluded. The share was calculated from unrounded areas. Output areas are rounded to 0.1 km² and shares to 0.1 percentage point.

**Limitations.** This is a raster-class estimate, not a measure of building footprints or total impervious surface. Pixel classification, 30 m resolution, county-edge inclusion, the unknown raster vintage, and the supplied county-area attribute limit precision and temporal interpretation. Water is excluded from the land-area denominator via `CENSUSAREA`; the raster numerator includes only developed classes.
'''
(out/'methods.md').write_text(methods)
# Validate artifacts, units/range, and ordering
with csv_path.open() as f: check=list(csv.DictReader(f))
assert [r['county'] for r in check]==['Miami-Dade','Broward','Palm Beach']
assert all(0<float(r['developed_share_pct'])<100 for r in check)
assert len(check)==3 and (out/'methods.md').stat().st_size>0
print('created',csv_path, (out/'methods.md'))
for r in rows: print(r['county'],f"{r['developed_area_km2']:.1f} km2",f"{r['developed_share_pct']:.1f}%")
print('csv rows validated',len(check),'files bytes',csv_path.stat().st_size,(out/'methods.md').stat().st_size)
