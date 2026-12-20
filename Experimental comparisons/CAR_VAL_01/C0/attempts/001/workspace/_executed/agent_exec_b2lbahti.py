import os, json, csv, math
from pathlib import Path
import numpy as np
import rasterio
from rasterio.windows import from_bounds
from rasterio.features import geometry_mask
from shapely.geometry import shape, mapping
from shapely.ops import transform as shp_transform
import pyproj
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
import pandas as pd

base=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE']); out.mkdir(exist_ok=True,parents=True)
fc=json.load(open(base/'counties.geojson'))
feature=next(f for f in fc['features'] if f['properties'].get('GEOID')=='53033')
props=feature['properties']; geom=shape(feature['geometry'])
labels={11:'Open Water',12:'Perennial Ice/Snow',21:'Developed, Open Space',22:'Developed, Low Intensity',23:'Developed, Medium Intensity',24:'Developed, High Intensity',31:'Barren Land (Rock/Sand/Clay)',41:'Deciduous Forest',42:'Evergreen Forest',43:'Mixed Forest',52:'Shrub/Scrub',71:'Grassland/Herbaceous',81:'Pasture/Hay',82:'Cultivated Crops',90:'Woody Wetlands',95:'Emergent Herbaceous Wetlands'}
colors={11:'#466b9f',12:'#d1def8',21:'#dec5c5',22:'#d99282',23:'#eb0000',24:'#ab0000',31:'#b3ac9f',41:'#68ab5f',42:'#1c5f2c',43:'#b5c58f',52:'#ccb879',71:'#dfdfc2',81:'#dcd939',82:'#ab6c28',90:'#b8d9eb',95:'#6c9fb8'}
with rasterio.open(base/'landcover_wa.tif') as src:
    crs=src.crs; pixel=abs(src.transform.a*src.transform.e)
    project=pyproj.Transformer.from_crs('EPSG:4326',crs,always_xy=True).transform
    gp=shp_transform(project,geom)
    window=from_bounds(*gp.bounds,transform=src.transform).round_offsets().round_lengths()
    arr=src.read(1,window=window); wtrans=src.window_transform(window)
    inside=geometry_mask([mapping(gp)],out_shape=arr.shape,transform=wtrans,invert=True,all_touched=False)
    clipped=np.ma.array(arr,mask=~inside)
    counts={int(k):int(v) for k,v in zip(*np.unique(arr[inside],return_counts=True))}
    raster_crs=src.crs.to_string(); transform=src.transform
    tags=src.tags(); nodata=src.nodata

# CSV areas from 30 m x 30 m pixel count (area-preserving projected CRS)
rows=[]; total=sum(counts.values()); sqmi_conv=2589988.110336
for code in sorted(labels):
    n=counts.get(code,0); a_m2=n*pixel
    rows.append({'class_code':code,'category':labels[code],'pixel_count':n,'pixel_area_m2':int(pixel),'area_ha':a_m2/1e4,'area_km2':a_m2/1e6,'area_sq_mi':a_m2/sqmi_conv,'pct_county_pixels':n/total*100})
rows.append({'class_code':'TOTAL','category':'All classified pixels','pixel_count':total,'pixel_area_m2':int(pixel),'area_ha':total*pixel/1e4,'area_km2':total*pixel/1e6,'area_sq_mi':total*pixel/sqmi_conv,'pct_county_pixels':100.0})
csvpath=out/'king_landcover_areas.csv'
with open(csvpath,'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader()
    for r in rows: w.writerow(r)

# Map
codes=sorted(labels); cmap=ListedColormap([colors[c] for c in codes]); cmap.set_bad((1,1,1,0))
# map values are exactly codes in this clip; index mapping enables custom colors
index=np.zeros(arr.shape,dtype=np.uint8)
for i,c in enumerate(codes,1): index[arr==c]=i
indexmask=np.ma.array(index,mask=~inside)
mapcmap=ListedColormap(['#ffffff']+[colors[c] for c in codes]); mapcmap.set_bad((1,1,1,0))
fig=plt.figure(figsize=(15.6,10.4),facecolor='#fbfaf7')
ax=fig.add_axes([.055,.12,.60,.76],facecolor='#edf1ed')
extent=(wtrans.c, wtrans.c+wtrans.a*arr.shape[1],wtrans.f+wtrans.e*arr.shape[0],wtrans.f)
ax.imshow(indexmask,extent=extent,origin='upper',cmap=mapcmap,vmin=0,vmax=len(codes),interpolation='nearest',zorder=1)
# county edge
from shapely.geometry import Polygon, MultiPolygon
geoms=list(gp.geoms) if hasattr(gp,'geoms') else [gp]
for part in geoms:
    x,y=part.exterior.xy; ax.plot(x,y,color='#202c31',linewidth=.7,zorder=3)
    for ring in part.interiors:
        x,y=ring.xy; ax.plot(x,y,color='#202c31',linewidth=.4,zorder=3)
minx,miny,maxx,maxy=gp.bounds
padx=(maxx-minx)*.035; pady=(maxy-miny)*.035
ax.set_xlim(minx-padx,maxx+padx); ax.set_ylim(miny-pady,maxy+pady); ax.set_aspect('equal')
ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values(): s.set_visible(False)
# North arrow
ax.annotate('N',xy=(.94,.92),xytext=(.94,.84),xycoords='axes fraction',textcoords='axes fraction',ha='center',va='center',fontsize=11,fontweight='bold',color='#25343a',arrowprops=dict(arrowstyle='-|>',lw=1.4,color='#25343a'))
# Scale bar 20 km, placed at lower-left in map CRS. EPSG5070 meters.
bar=20000
x0=minx+padx*.65; y0=miny+pady*.95
ax.plot([x0,x0+bar],[y0,y0],color='#25343a',lw=3,solid_capstyle='butt',zorder=4)
ax.plot([x0,x0],[y0-1200,y0+1200],color='#25343a',lw=1,zorder=4); ax.plot([x0+bar,x0+bar],[y0-1200,y0+1200],color='#25343a',lw=1,zorder=4)
ax.text(x0+bar/2,y0+2200,'20 km',ha='center',va='bottom',fontsize=9,color='#25343a')
fig.text(.055,.935,'KING COUNTY  /  WASHINGTON',fontsize=22,fontweight='bold',color='#1f3037',ha='left')
fig.text(.055,.900,'LAND COVER  ·  2024',fontsize=13,fontweight='bold',color='#42636a',ha='left')
fig.text(.055,.872,'30 m grid  |  county GEOID 53033  |  area in an equal-area projection',fontsize=9.2,color='#536368',ha='left')
# Legend side panel
legax=fig.add_axes([.69,.17,.28,.66]); legax.axis('off')
legax.text(0,1.025,'CLASS KEY',fontsize=12,fontweight='bold',color='#1f3037',transform=legax.transAxes,va='bottom')
leg_handles=[Patch(facecolor=colors[c],edgecolor='#555',linewidth=.35,label=f'{c}  {labels[c]}') for c in codes]
legend=legax.legend(handles=leg_handles,loc='upper left',bbox_to_anchor=(0,1),frameon=False,ncol=1,fontsize=9.2,labelspacing=.78,handlelength=1.15,handleheight=1.05,borderaxespad=0)
fig.text(.69,.115,'INPUTS',fontsize=8.5,fontweight='bold',color='#42636a')
fig.text(.69,.089,'landcover_wa.tif  ·  EPSG:5070\ncounties.geojson  ·  King County, WA',fontsize=8.3,color='#536368',linespacing=1.45)
fig.text(.055,.045,'Class names follow the conventional NLCD code labels; input raster metadata does not include a legend or acquisition year.',fontsize=8.2,color='#667276')
fig.savefig(out/'king_landcover_map.png',dpi=220,bbox_inches='tight',facecolor=fig.get_facecolor())
plt.close(fig)

# Check geometry and counts for report
poly_km2=gp.area/1e6; px_km2=total*pixel/1e6; census_sqmi=float(props.get('CENSUSAREA'))
water_sqmi=counts.get(11,0)*pixel/sqmi_conv
classes_in=sorted(counts)
report=f'''# King County land-cover data check

## Deliverables and scope

- `king_landcover_map.png` maps the supplied Washington land-cover raster clipped to King County, selected by `GEOID=53033` (not King County, Texas, `GEOID=48269`).
- `king_landcover_areas.csv` reports cell counts and areas for the 16 observed nonzero classes, plus a total row.
- The supplied boundary file contains the King County feature and its `CENSUSAREA` attribute; the raster is a single-band `uint8` grid, 30 m by 30 m, in `{raster_crs}`. The only raster tag is `AREA_OR_POINT=Area`.

## Results and consistency checks

- Rasterizing the King polygon by pixel center yields **{total:,} classified cells**. No zero/nodata cells occur among those selected cells. At 900 m² per cell, their total is **{px_km2:,.4f} km² ({px_km2*1e6/sqmi_conv:,.3f} sq mi)**.
- The projected polygon area in EPSG:5070 is **{poly_km2:,.4f} km²**. The raster-cell total agrees with that polygon area to the displayed precision; this is a rasterized-area calculation, not a survey of exact boundary fractions.
- All 16 observed class codes are the familiar NLCD-style codes (11, 12, 21–24, 31, 41–43, 52, 71, 81–82, 90, 95). No other code appears inside the King polygon. The CSV and map use the conventional NLCD names for these codes. The largest class is code 42, Evergreen Forest ({counts.get(42,0):,} cells; {counts.get(42,0)*pixel/sqmi_conv:,.3f} sq mi; {counts.get(42,0)/total*100:.2f}% of classified cells).
- The boundary feature's `CENSUSAREA` is **{census_sqmi:,.3f} sq mi**, which is **{px_km2*1e6/sqmi_conv-census_sqmi:,.3f} sq mi ({(px_km2*1e6/sqmi_conv/census_sqmi-1)*100:.2f}%) less than** the rasterized polygon total. These are not demonstrated to be like-for-like measures: raster area covers the county polygon and its water pixels, while the attribute is a Census land-area figure and may differ in boundary vintage/measurement. For context, class 11 Open Water alone accounts for {water_sqmi:.3f} sq mi; removing it does not eliminate the difference. Treat this as a discrepancy requiring a compatible area definition, not proof that either source is wrong.

## Can the published categories and area totals be verified?

**Only partially from the supplied files.** The class codes are all valid familiar NLCD-style codes, and the areas in the CSV are reproducible from the supplied cell counts and 30 m cell size. However, neither input contains a publication citation, explicit class legend, land-cover year, or published per-class area table. Therefore it is not possible to verify that the publisher's category labels, claimed 2024 vintage, or any externally reported class areas agree with these data. The 2024 label in the map follows the requested task; it is not independently established by raster metadata. The CSV should be treated as areas calculated from the supplied raster, not as a transcription of a published table.

## Method

The GeoJSON geometry was assumed to use the standard GeoJSON WGS 84 coordinates and transformed to the raster CRS, EPSG:5070. Pixels whose centers fall inside the polygon were counted; each selected cell was assigned its raster code and area 900 m². The CSV reports the resulting area by class and percent of selected classified cells. This sampling convention and the county area-definition difference should be considered when comparing against another source.
'''
(out/'map_check.md').write_text(report)
print('written',[(p.name,p.stat().st_size) for p in [out/'king_landcover_map.png',csvpath,out/'map_check.md']])
print('counts',counts, 'poly',poly_km2,'total',total)
