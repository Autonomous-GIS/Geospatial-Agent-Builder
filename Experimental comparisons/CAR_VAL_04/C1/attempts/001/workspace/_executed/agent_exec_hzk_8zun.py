from pathlib import Path
import os
script = r'''#!/usr/bin/env python3
"""Build and validate a Centre County, PA elevation map from local inputs.
Inputs (read-only): AGENT_DATA_DIR/counties.geojson and elevation_pa.tif.
Outputs in AGENT_WORKSPACE: map.png, map_data.csv, decision_note.md.
Native-cell statistics are computed from the source grid; reprojection is only for display.
"""
import os, csv, math
from pathlib import Path
import numpy as np
import geopandas as gpd
import rasterio
from rasterio.mask import mask as rio_mask
from rasterio.features import geometry_mask
from rasterio.warp import calculate_default_transform, reproject, Resampling
from shapely.geometry import mapping
from scipy.ndimage import distance_transform_edt
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable

DATA=Path(os.environ.get('AGENT_DATA_DIR','Data')); OUT=Path(os.environ.get('AGENT_WORKSPACE','.'))
OUT.mkdir(parents=True,exist_ok=True)
RASTER=DATA/'elevation_pa.tif'; VECT=DATA/'counties.geojson'; MAP_CRS='EPSG:26918'
counties=gpd.read_file(VECT)
sel=counties[(counties.NAME.str.casefold()=='centre') & (counties.STATEFP.astype(str).str.zfill(2)=='42')]
if len(sel)!=1: raise ValueError(f'Expected one Centre County, PA polygon, found {len(sel)}')
county=sel.to_crs('EPSG:4269').geometry.iloc[0]
county_map=gpd.GeoSeries([county],crs='EPSG:4269').to_crs(MAP_CRS).iloc[0]
area_km2=county_map.area/1e6; area_sqmi=county_map.area/2589988.110336
with rasterio.open(RASTER) as src:
    if src.count!=1 or src.crs is None: raise ValueError('Expected one raster band and a declared CRS')
    raster_crs=src.crs.to_string(); res=src.res; nodata=src.nodata; dtype=src.dtypes[0]
    full_bounds=tuple(src.bounds); full_wh=(src.width,src.height)
    clipped, tr=rio_mask(src,[mapping(county)],crop=True,filled=False,all_touched=False)
    raw=np.asarray(clipped[0].data,dtype=np.float32)
    in_county=geometry_mask([mapping(county)],out_shape=raw.shape,transform=tr,invert=True,all_touched=False)
    valid=in_county & ~np.ma.getmaskarray(clipped[0]) & np.isfinite(raw)
    if nodata is not None: valid &= raw!=nodata
    n_inside=int(in_county.sum()); n_valid=int(valid.sum())
    if n_valid==0: raise ValueError('No valid elevation values in county')
    z=raw[valid].astype(np.float64); quant=np.percentile(z,[1,5,25,50,75,95,99])
    if n_valid/n_inside<0.99: raise ValueError('County valid-cell coverage below 99%')
    stats={'valid_cell_count':n_valid,'county_inside_cell_count':n_inside,'valid_cell_coverage_pct':100*n_valid/n_inside,
       'elevation_min':float(z.min()),'elevation_p01':float(quant[0]),'elevation_p05':float(quant[1]),
       'elevation_p25':float(quant[2]),'elevation_median':float(quant[3]),'elevation_p75':float(quant[4]),
       'elevation_p95':float(quant[5]),'elevation_p99':float(quant[6]),'elevation_max':float(z.max()),
       'elevation_mean':float(z.mean()),'elevation_stddev':float(z.std())}
    src_nodata=nodata if nodata is not None else -9999.0
    source=np.where(valid,raw,src_nodata).astype('float32')
    bounds=rasterio.transform.array_bounds(raw.shape[0],raw.shape[1],tr)
    dst_tr,dw,dh=calculate_default_transform(src.crs,MAP_CRS,raw.shape[1],raw.shape[0],*bounds,resolution=30.0)
    dst=np.full((dh,dw),src_nodata,dtype='float32')
    reproject(source=source,destination=dst,src_transform=tr,src_crs=src.crs,src_nodata=src_nodata,
              dst_transform=dst_tr,dst_crs=MAP_CRS,dst_nodata=src_nodata,resampling=Resampling.bilinear)
# Reprojection is only map rendering; clip it to the projected county boundary.
in_map=geometry_mask([mapping(county_map)],out_shape=dst.shape,transform=dst_tr,invert=True,all_touched=False)
map_valid=in_map & np.isfinite(dst) & (dst!=src_nodata)
map_coverage=100*map_valid.sum()/max(1,in_map.sum())
if not map_valid.any() or map_coverage<99: raise ValueError(f'Projected display-grid coverage low ({map_coverage:.2f}%)')

# CSV: inputs, geographic extent, coverage, native-cell statistics, display-grid metadata.
rows=[]
def add(k,v,u='',method=''): rows.append({'metric':k,'value':v,'units':u,'method_or_note':method})
minlon,minlat,maxlon,maxlat=county.bounds
for k,v,u,m in [
 ('dataset',RASTER.name,'','Read-only elevation source'),('county','Centre County, Pennsylvania','','Selected by NAME and STATEFP'),
 ('county_geoid',str(sel.GEOID.iloc[0]),'','Supplied boundary identifier'),('county_boundary_crs',str(sel.crs),'','Input polygon CRS'),
 ('raster_crs',raster_crs,'','Source horizontal CRS'),('raster_dtype',dtype,'','Source band type'),('raster_nodata',nodata,'','Source NoData value'),
 ('raster_width',full_wh[0],'pixels','Full source raster'),('raster_height',full_wh[1],'pixels','Full source raster'),
 ('raster_pixel_size_x',res[0],'degrees','Native source grid'),('raster_pixel_size_y',res[1],'degrees','Native source grid'),
 ('county_west',minlon,'degrees longitude','Boundary bounds in NAD83 EPSG:4269'),('county_south',minlat,'degrees latitude','Boundary bounds in NAD83 EPSG:4269'),
 ('county_east',maxlon,'degrees longitude','Boundary bounds in NAD83 EPSG:4269'),('county_north',maxlat,'degrees latitude','Boundary bounds in NAD83 EPSG:4269'),
 ('county_area',area_km2,'km2',f'Polygon area calculated in {MAP_CRS}'),('county_area',area_sqmi,'square miles',f'Polygon area calculated in {MAP_CRS}'),
 ('county_rasterized_cells',n_inside,'cells','Pixel-center inclusion, all_touched=False'),('valid_elevation_cells',n_valid,'cells','Valid source cells within county'),
 ('valid_cell_coverage',stats['valid_cell_coverage_pct'],'percent','Valid cells / county-interior pixel-center cells')]: add(k,v,u,m)
for k in ['elevation_min','elevation_p01','elevation_p05','elevation_p25','elevation_median','elevation_p75','elevation_p95','elevation_p99','elevation_max','elevation_mean','elevation_stddev']:
    add(k,stats[k],'source vertical units (not declared)','All valid native-resolution cells; unweighted')
add('render_crs',MAP_CRS,'','Map only; source reprojected for display')
add('render_resolution',30,'metres','Nominal projected pixel size; map only')
add('render_valid_coverage',map_coverage,'percent','Valid map cells / projected county interior')
with (OUT/'map_data.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=['metric','value','units','method_or_note']);w.writeheader();w.writerows(rows)

# Shaded color relief. Vertical scale assumes metre-valued heights only for illustration.
fill=dst.copy(); nearest=distance_transform_edt(~map_valid,return_distances=False,return_indices=True)
fill[~map_valid]=fill[tuple(nearest[:,~map_valid])]
gyrow,gx=np.gradient(fill.astype(float),30.,30.); gyn=-gyrow
az,alt=math.radians(315),math.radians(45)
normal=np.sqrt(gx*gx+gyn*gyn+1)
light=(-gx*math.sin(az)-gyn*math.cos(az)+math.sin(alt))/normal
shade=np.clip(.35+.65*np.maximum(light,0),0,1)
vmin,vmax=stats['elevation_min'],stats['elevation_max']; norm=Normalize(vmin,vmax); cmap=plt.get_cmap('terrain')
rgb=cmap(norm(np.clip(dst,vmin,vmax)));rgb[...,:3]*=(.55+.45*shade[...,None]);rgb[...,3]=map_valid.astype(float)
left,top=dst_tr*(0,0);right,bottom=dst_tr*(dst.shape[1],dst.shape[0]);extent=(left,right,bottom,top)
bx0,by0,bx1,by1=county_map.bounds
fig=plt.figure(figsize=(10.8,9),facecolor='white');ax=fig.add_axes([.07,.13,.76,.75])
ax.imshow(rgb,extent=extent,origin='upper',interpolation='nearest',zorder=1)
gpd.GeoSeries([county_map],crs=MAP_CRS).boundary.plot(ax=ax,color='#202a35',linewidth=1.5,zorder=3)
px,py=(bx1-bx0)*.045,(by1-by0)*.045;ax.set_xlim(bx0-px,bx1+px);ax.set_ylim(by0-py,by1+py);ax.set_aspect('equal')
ax.set_xlabel('Easting — UTM zone 18N (km)',fontsize=9);ax.set_ylabel('Northing — UTM zone 18N (km)',fontsize=9)
ax.ticklabel_format(style='plain',axis='both',useOffset=False)
ax.set_xticklabels([f'{x/1000:.0f}' for x in ax.get_xticks()],fontsize=8);ax.set_yticklabels([f'{y/1000:.0f}' for y in ax.get_yticks()],fontsize=8)
ax.grid(color='white',alpha=.55,linewidth=.6,zorder=2)
ax.set_title('Centre County, Pennsylvania',loc='left',fontsize=18,weight='bold',pad=12,color='#1d2d3e')
ax.text(0,1.005,'Elevation and shaded relief  |  NAD83 geographic source · 30 m projected display grid',transform=ax.transAxes,fontsize=9,color='#435466',va='bottom')
summary=(f"Native source cells: {n_valid:,} ({stats['valid_cell_coverage_pct']:.2f}% valid)\n"
         f"Elevation range: {stats['elevation_min']:.1f}–{stats['elevation_max']:.1f}\n"
         f"Mean: {stats['elevation_mean']:.1f}  |  Median: {stats['elevation_median']:.1f}\nCounty area: {area_km2:,.0f} km²")
ax.text(.025,.97,summary,transform=ax.transAxes,va='top',ha='left',fontsize=8.7,color='#162332',
        bbox=dict(boxstyle='round,pad=.5',facecolor='white',edgecolor='#536879',alpha=.92),zorder=5)
ax.annotate('N',xy=(.94,.92),xytext=(.94,.82),xycoords='axes fraction',textcoords='axes fraction',ha='center',va='center',fontsize=10,weight='bold',color='#172536',arrowprops=dict(arrowstyle='-|>',lw=1.6,color='#172536'),zorder=6)
bar=10000.;sx=bx0+(bx1-bx0)*.07;sy=by0+(by1-by0)*.055
ax.plot([sx,sx+bar],[sy,sy],color='white',lw=5,zorder=7);ax.plot([sx,sx+bar],[sy,sy],color='#162332',lw=2,zorder=8)
for xx in [sx,sx+bar]:ax.plot([xx,xx],[sy-350,sy+350],color='#162332',lw=1.2,zorder=8)
ax.text(sx+bar/2,sy+(by1-by0)*.014,'10 km',ha='center',va='bottom',fontsize=8.5,color='#162332',bbox=dict(facecolor='white',edgecolor='none',alpha=.8,pad=1.5),zorder=8)
sm=ScalarMappable(norm=norm,cmap=cmap);sm.set_array([]);cax=fig.add_axes([.14,.065,.59,.022]);cb=fig.colorbar(sm,cax=cax,orientation='horizontal')
cb.set_label('Elevation (source values; vertical unit not encoded, likely metres)',fontsize=8.5,labelpad=4);cb.ax.tick_params(labelsize=8,length=2)
fig.text(.07,.025,f'Source: supplied elevation_pa.tif and counties.geojson. Native-cell statistics; hillshade assumes metre heights. Bounds: {minlon:.3f}–{maxlon:.3f}° lon, {minlat:.3f}–{maxlat:.3f}° lat. Not an accuracy assessment.',fontsize=7.1,color='#465766',ha='left')
fig.savefig(OUT/'map.png',dpi=220,facecolor='white');plt.close(fig)

note=f"""# Decision note — Centre County elevation map

**Decision: suitable as a county-scale descriptive elevation map; not certified for engineering, survey, or accuracy-critical use.** The supplied Centre County polygon (GEOID {sel.GEOID.iloc[0]}) clips the single-band elevation raster in {raster_crs}. Boundary coverage is {minlon:.5f}° to {maxlon:.5f}° longitude and {minlat:.5f}° to {maxlat:.5f}° latitude (NAD83); projected polygon area is {area_km2:,.1f} km² ({area_sqmi:,.1f} mi²).

**Validation:** The raster opens and has a declared CRS, one float32 band, {res[0]:.8f}° × {res[1]:.8f}° grid, and NoData −9999. Of {n_inside:,} pixel-center cells rasterized inside the county, {n_valid:,} contain valid finite elevation ({stats['valid_cell_coverage_pct']:.3f}%); no NaN/Inf occurred among valid values. Native-cell elevations range {stats['elevation_min']:.2f}–{stats['elevation_max']:.2f}; mean {stats['elevation_mean']:.2f}, median {stats['elevation_median']:.2f}, standard deviation {stats['elevation_stddev']:.2f}. Only the display is reprojected to UTM 18N at nominal 30 m; reported statistics use source-resolution cells.

**Limitations:** Vertical units and datum are absent from raster metadata. Values are plausible for metres in this region, but that is an inference; the legend says source values (likely metres). The illustrative hillshade assumes metres. No independent elevation reference or accuracy specification was provided, so vertical accuracy, datum correctness, and precision-analysis suitability are **not assessed**. Angular pixel spacing does not establish accuracy.

Source inputs were read-only. `analysis.py` records the processing and checks; `map_data.csv` contains metadata and terrain statistics.
"""
(OUT/'decision_note.md').write_text(note,encoding='utf-8')
print('Outputs generated:',[(p.name,p.stat().st_size) for p in [OUT/'map.png',OUT/'map_data.csv',OUT/'decision_note.md']])
print('valid cells',n_valid,'/',n_inside,'coverage',stats['valid_cell_coverage_pct'],'range',stats['elevation_min'],stats['elevation_max'],'mean',stats['elevation_mean'])
'''
ws=Path(os.environ['AGENT_WORKSPACE']); (ws/'analysis.py').write_text(script,encoding='utf-8')
print('saved analysis.py',len(script))
exec(compile(script,str(ws/'analysis.py'),'exec'))