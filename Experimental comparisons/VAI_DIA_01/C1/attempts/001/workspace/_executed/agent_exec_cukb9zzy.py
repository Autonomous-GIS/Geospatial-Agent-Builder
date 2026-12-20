code = r"""#!/usr/bin/env python3
# King County land-cover coverage audit. Source inputs are read-only.
import os, csv
import numpy as np
import geopandas as gpd
import rasterio
from rasterio.windows import from_bounds
from rasterio.features import geometry_mask
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch

DATA=os.environ.get('AGENT_DATA_DIR','.'); OUT=os.environ.get('AGENT_WORKSPACE','.')
os.makedirs(OUT,exist_ok=True)
counties=gpd.read_file(os.path.join(DATA,'counties.geojson'))
king=counties[(counties.STATEFP.astype(str).str.zfill(2)=='53')&(counties.NAME=='King')]
if len(king)!=1: raise ValueError(f'Expected one King County, WA feature; got {len(king)}')
with rasterio.open(os.path.join(DATA,'landcover_wa.tif')) as src:
    if src.crs is None or king.crs is None: raise ValueError('Missing CRS')
    kp=king.to_crs(src.crs); geom=kp.geometry.iloc[0]; b=geom.bounds; rb=src.bounds
    if b[0]<rb.left or b[1]<rb.bottom or b[2]>rb.right or b[3]>rb.top:
        raise ValueError('County extends outside raster footprint')
    win=from_bounds(*b,transform=src.transform).round_offsets().round_lengths()
    arr=src.read(1,window=win); tr=src.window_transform(win)
    inside=geometry_mask([geom.__geo_interface__],out_shape=arr.shape,transform=tr,invert=True,all_touched=False)
    nd=src.nodata
    missing=inside & ((arr==nd) if nd is not None else np.zeros(arr.shape,bool))
    valid=inside & ~missing
    developed=valid & np.isin(arr,[21,22,23,24]); water=valid & (arr==11)
    other=valid & ~developed & ~water
    counts={'developed':int(developed.sum()),'water':int(water.sum()),'other_land_cover':int(other.sum()),'missing_coverage':int(missing.sum())}
    ncounty=int(inside.sum())
    if sum(counts.values())!=ncounty: raise AssertionError('Categories do not partition county cells')
    pix_km2=abs(src.transform.a*src.transform.e-src.transform.b*src.transform.d)/1e6
    crs=src.crs.to_string(); unique=np.unique(arr[valid]).tolist(); resolution=src.res
allvalid=counts['developed']+counts['water']+counts['other_land_cover']
nonwater=counts['developed']+counts['other_land_cover']
pctall=100*counts['developed']/allvalid
pctnon=100*counts['developed']/nonwater
county_pct={c:100*n/ncounty for c,n in counts.items()}

with open(os.path.join(OUT,'coverage_audit.csv'),'w',newline='',encoding='utf-8') as f:
    fields=['record_type','category','pixel_count','area_km2','denominator_pixels','percentage','denominator_definition','notes']
    w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
    for cat in ('developed','water','other_land_cover','missing_coverage'):
        w.writerow(dict(record_type='coverage',category=cat,pixel_count=counts[cat],area_km2=f'{counts[cat]*pix_km2:.6f}',denominator_pixels=ncounty,percentage=f'{county_pct[cat]:.6f}',denominator_definition='All King County raster-grid cells whose centers fall inside county',notes='Developed=21-24; water=11; declared NoData=missing; other nonzero values=other valid'))
    for cat,denom,pct,definition in [('developed_pct_all_valid',allvalid,pctall,'All valid land-cover cells: developed + water + other'),('developed_pct_nonwater',nonwater,pctnon,'Valid nonwater cells: developed + other; excludes code 11')]:
        w.writerow(dict(record_type='developed_percentage',category=cat,pixel_count=counts['developed'],area_km2=f'{counts["developed"]*pix_km2:.6f}',denominator_pixels=denom,percentage=f'{pct:.6f}',denominator_definition=definition,notes='Developed numerator is codes 21-24; missing excluded'))

classes=np.zeros(arr.shape,dtype=np.uint8); classes[inside & missing]=1; classes[developed]=2; classes[water]=3; classes[other]=4
shown=np.ma.array(classes,mask=~inside)
cmap=ListedColormap(['#d9d9d9','#c83e4d','#2389bd','#8ab17d']); norm=BoundaryNorm([0.5,1.5,2.5,3.5,4.5],cmap.N)
fig,ax=plt.subplots(figsize=(9,8),constrained_layout=True)
extent=(tr.c,tr.c+arr.shape[1]*tr.a,tr.f+arr.shape[0]*tr.e,tr.f)
ax.imshow(shown,cmap=cmap,norm=norm,extent=extent,interpolation='nearest',origin='upper')
kp.boundary.plot(ax=ax,color='#222222',linewidth=.65)
ax.set_title('King County, Washington — land-cover coverage\n30 m raster; county pixel-center inclusion')
ax.set_xlabel(f'Easting ({crs})'); ax.set_ylabel('Northing (m)')
handles=[Patch(facecolor='#c83e4d',label='Developed (21–24)'),Patch(facecolor='#2389bd',label='Water (11)'),Patch(facecolor='#8ab17d',label='Other valid land cover'),Patch(facecolor='#d9d9d9',label='Missing / NoData')]
ax.legend(handles=handles,loc='lower left',framealpha=.95)
fig.savefig(os.path.join(OUT,'coverage_map.png'),dpi=180); plt.close(fig)

note=f'''# King County land-cover coverage audit

## Decision
Developed land is **{pctall:.2f}% of all valid land-cover area** and **{pctnon:.2f}% of valid nonwater land** ({pctnon-pctall:+.2f} percentage points when water is excluded). Missing coverage is reported separately and excluded from both denominators. The CSV contains category counts, estimated area, county-grid shares, and both developed-percentage calculations.

## Method and assumptions
Inputs: `landcover_wa.tif` and `counties.geojson` in `AGENT_DATA_DIR`. The raster is a 30 m, one-band uint8 GeoTIFF in {crs}; pixel area is {pix_km2*1e6:.0f} m². King County, Washington (GEOID 53033) was projected to raster CRS. Cells are assigned to the county by center (`all_touched=False`); the four categories partition {ncounty:,} in-county cells. Assumed NLCD-style legend (no legend metadata was supplied): code 0/declared NoData = missing; 11 = open water; 21–24 = developed; every other nonzero code = other valid land cover. Observed valid codes: {', '.join(map(str,unique))}. The equal-area raster grid allows pixel counts to represent area.

## Limitations and use
This is a coverage/composition audit, not an independent thematic-accuracy assessment; verify the assumed class legend with authoritative product documentation before consequential use. The raster covers the county bounding box. Boundary positional accuracy and classification accuracy were not assessed. Missing means NoData within the county grid, not a valid non-developed class. Appropriate for county-level summary, not parcel-level decisions.
'''
if len(note.split())>400: raise AssertionError('Note exceeds 400 words')
open(os.path.join(OUT,'decision_note.md'),'w',encoding='utf-8').write(note)
print(dict(counts=counts,county_cells=ncounty,all_valid=allvalid,nonwater=nonwater,pct_all_valid=pctall,pct_nonwater=pctnon,observed_codes=unique,note_words=len(note.split()),crs=crs))
"""
path=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
open(path,'w',encoding='utf-8').write(code)
print('saved',path,len(code))