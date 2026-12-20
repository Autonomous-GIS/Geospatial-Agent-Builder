#!/usr/bin/env python3
"""Create coordinated, point-only PM2.5 and categorical land-cover maps.
Inputs are the read-only files in AGENT_DATA_DIR; outputs go to AGENT_WORKSPACE.
"""
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.windows import from_bounds
from rasterio.enums import Resampling
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.lines import Line2D
from shapely.geometry import box

DATA = Path(os.environ['AGENT_DATA_DIR'])
OUT = Path(os.environ['AGENT_WORKSPACE'])
OUT.mkdir(parents=True, exist_ok=True)
TARGET_CRS = 'EPSG:5070'  # NAD83 / Conus Albers, metres; matches land-cover raster.
COUNTY_GEOID = '53033'

# Read only the columns used; keep the provided inputs untouched.
cols = ['state_fips','county_fips','site_num','poc','latitude','longitude',
        'date_local','pm25_daily_mean','units','sample_duration']
obs = pd.read_csv(DATA/'pm25_daily.csv', usecols=cols)
obs['date_local'] = pd.to_datetime(obs['date_local'], errors='coerce')
king_2024 = obs[(obs.state_fips == 53) & (obs.county_fips == 33) &
                (obs.date_local >= '2024-01-01') & (obs.date_local < '2025-01-01')].copy()
if king_2024.empty:
    raise ValueError('No King County 2024 observations in input.')

# Unique physical locations are site_num + coordinates, not channel/POC.
site_locations = (king_2024.groupby('site_num', as_index=False)
                  .agg(latitude=('latitude','first'), longitude=('longitude','first'),
                       n_coords=('latitude','nunique'), n_lon=('longitude','nunique')))
if (site_locations[['n_coords','n_lon']] != 1).any().any():
    raise ValueError('A site_num has inconsistent coordinates; resolve before mapping.')
# Use a common, daily-average-like support and one channel per site. The near-daily
# 24-HR BLK AVG stream avoids mixing hourly values or sparse 24 HOUR channels.
sel = king_2024[king_2024.sample_duration.eq('24-HR BLK AVG')].copy()
if sel.empty:
    raise ValueError('No 24-HR BLK AVG records.')
channels = sel.groupby('site_num').poc.nunique()
if (channels != 1).any():
    raise ValueError('Expected one 24-HR BLK AVG POC per site; explicit selection required.')
sel['pm25_daily_mean'] = pd.to_numeric(sel.pm25_daily_mean, errors='coerce')
sel = sel.dropna(subset=['pm25_daily_mean','latitude','longitude'])
# Daily records should not be replicated within the selected site/channel/date.
if sel.duplicated(['site_num','poc','date_local']).any():
    raise ValueError('Duplicate selected site/channel/date records found.')
summary = (sel.groupby(['site_num','poc'],as_index=False)
           .agg(latitude=('latitude','first'), longitude=('longitude','first'),
                n_observations=('pm25_daily_mean','count'),
                first_date=('date_local','min'), last_date=('date_local','max'),
                mean_pm25=('pm25_daily_mean','mean'), median_pm25=('pm25_daily_mean','median'),
                min_pm25=('pm25_daily_mean','min'), max_pm25=('pm25_daily_mean','max'),
                units=('units','first')))
summary = summary.sort_values('site_num').reset_index(drop=True)
if set(summary.site_num) != set(site_locations.site_num):
    raise ValueError('Selected channel does not represent all recorded physical sites.')
if summary.units.nunique() != 1:
    raise ValueError('Mixed units in selected records.')
summary['first_date'] = summary.first_date.dt.strftime('%Y-%m-%d')
summary['last_date'] = summary.last_date.dt.strftime('%Y-%m-%d')
summary['support'] = '24-HR BLK AVG'
summary['site_id_definition'] = 'site_num; POC is a measurement channel, not a separate location'
summary = summary[['site_num','poc','latitude','longitude','support','n_observations',
                   'first_date','last_date','mean_pm25','median_pm25','min_pm25',
                   'max_pm25','units','site_id_definition']]
summary.to_csv(OUT/'mapped_values.csv', index=False, float_format='%.4f')

counties = gpd.read_file(DATA/'counties.geojson')
king = counties[counties['GEOID'].astype(str) == COUNTY_GEOID].to_crs(TARGET_CRS)
if len(king) != 1:
    raise ValueError('Expected exactly one King County polygon (GEOID 53033).')
counties_p = counties.to_crs(TARGET_CRS)
# A common extent with a regional margin, useful for seeing the monitor cluster
# against more remote parts of the county and developed neighboring counties.
minx,miny,maxx,maxy = king.total_bounds
pad = 35000.0
extent = (minx-pad,miny-pad,maxx+pad,maxy+pad)
region = box(*extent)
nearby = counties_p[counties_p.geometry.intersects(region)].copy()

pts = gpd.GeoDataFrame(summary.copy(), geometry=gpd.points_from_xy(summary.longitude,summary.latitude),
                       crs='EPSG:4326').to_crs(TARGET_CRS)
# Point-only monitor map: land/background color is deliberately not a pollution surface.
fig, ax = plt.subplots(figsize=(10.5,8.2), constrained_layout=True)
fig.patch.set_facecolor('white'); ax.set_facecolor('#dcebf2')
nearby.plot(ax=ax, color='#f4f2ed', edgecolor='#aeb7bd', linewidth=0.8, zorder=1)
king.boundary.plot(ax=ax, color='#303b43', linewidth=2.0, zorder=2)
# County labels only; these are geography, not monitoring stations.
for geoid in ['53033','53053','53035','53061','53067']:
    row=nearby[nearby.GEOID.astype(str)==geoid]
    if len(row):
        pt=row.geometry.iloc[0].representative_point()
        if extent[0] < pt.x < extent[2] and extent[1] < pt.y < extent[3]:
            ax.text(pt.x,pt.y,row.NAME.iloc[0],ha='center',va='center',fontsize=8,
                    color='#6b7378',zorder=3)
vals=pts.mean_pm25.to_numpy()
sc=ax.scatter(pts.geometry.x,pts.geometry.y,c=vals,cmap='viridis',s=115,
              edgecolor='black',linewidth=0.8,zorder=5)
# Intentional offsets separate closely spaced labels; leader lines return to sites.
offsets={30:(8500,8500),57:(-11000,-6500),69:(8500,-6500),80:(11000,1000)}
for row in pts.itertuples():
    dx,dy=offsets.get(int(row.site_num),(4000,2500))
    ax.annotate(f'Site {int(row.site_num)}\n{row.mean_pm25:.2f}',
                xy=(row.geometry.x,row.geometry.y),xytext=(row.geometry.x+dx,row.geometry.y+dy),
                fontsize=8.5,ha='center',va='center',zorder=6,
                bbox=dict(boxstyle='round,pad=0.25',fc='white',ec='#666',alpha=.94),
                arrowprops=dict(arrowstyle='-',color='#444',lw=.8))
cb=fig.colorbar(sc,ax=ax,shrink=.76,pad=.025)
cb.set_label('Mean recorded 24-HR BLK AVG PM₂.₅ (µg/m³, LC)')
ax.text(.02,.02,'No monitoring site shown = no recorded site here; this map makes no claim about PM₂.₅ levels between sites.',
        transform=ax.transAxes,fontsize=8.5,ha='left',va='bottom',
        bbox=dict(boxstyle='round,pad=.4',fc='white',ec='#65747c',alpha=.95),zorder=8)
ax.set_xlim(extent[0],extent[2]); ax.set_ylim(extent[1],extent[3]); ax.set_aspect('equal')
ax.set_xlabel('NAD83 / Conus Albers easting (m)'); ax.set_ylabel('NAD83 / Conus Albers northing (m)')
ax.set_title('Recorded 2024 PM₂.₅ monitoring sites | King County, Washington',loc='left',fontsize=14,weight='bold',pad=13)
ax.text(0,1.01,'Point color and label show the site mean of valid 24-hour block-average records; points only, no interpolation.',
        transform=ax.transAxes,fontsize=9,color='#41494e',va='bottom')
fig.savefig(OUT/'monitor_map.png',dpi=220,bbox_inches='tight'); plt.close(fig)

# Read/crop categorical raster, preserve its classes with nearest-neighbour display.
with rasterio.open(DATA/'landcover_wa.tif') as src:
    if src.crs is None or src.crs.to_string() != TARGET_CRS:
        raise ValueError(f'Unexpected raster CRS: {src.crs}')
    win=from_bounds(*extent,transform=src.transform).round_offsets().round_lengths()
    # Clamp window to raster bounds.
    win=win.intersection(rasterio.windows.Window(0,0,src.width,src.height))
    if win.width <= 0 or win.height <= 0: raise ValueError('Map extent outside land-cover raster.')
    # Downsample only for display. Nearest keeps categorical codes intact.
    out_h=min(2200,int(win.height)); out_w=min(2600,int(win.width))
    raw=src.read(1,window=win,out_shape=(out_h,out_w),resampling=Resampling.nearest)
    left,bottom,right,top=rasterio.windows.bounds(win,src.transform)
    # matplotlib.imshow expects (left, right, bottom, top), unlike rasterio.bounds.
    raster_extent=(left,right,bottom,top)
    nodata=src.nodata
# Group standard NLCD-style codes for legible regional context; unknown codes remain blank.
# 0/nodata is not assigned a class.
groups=[11,21,31,41,81,90]
group_labels=['Water / ice (11,12)','Developed (21–24)','Barren / shrub / grass (31,52,71)',
              'Forest (41–43)','Pasture / crops (81,82)','Wetlands (90,95)']
group_colors=['#5a9fc5','#d73027','#d6c98e','#25854a','#e8a948','#68b8a5']
lookup={11:0,12:0,21:1,22:1,23:1,24:1,31:2,52:2,71:2,41:3,42:3,43:3,81:4,82:4,90:5,95:5}
grouped=np.full(raw.shape,-1,dtype=np.int8)
for code,idx in lookup.items(): grouped[raw==code]=idx
if nodata is not None: grouped[raw==nodata]=-1
masked=np.ma.masked_less(grouped,0)
cmap=ListedColormap(group_colors); cmap.set_bad('white')
norm=BoundaryNorm(np.arange(-.5,len(groups)+.5,1),len(groups))
fig,ax=plt.subplots(figsize=(10.5,8.2),constrained_layout=True)
fig.patch.set_facecolor('white'); ax.set_facecolor('#eaf1f4')
ax.imshow(masked,extent=raster_extent,origin='upper',interpolation='nearest',cmap=cmap,norm=norm,zorder=1)
nearby.boundary.plot(ax=ax,color='#58636a',linewidth=.65,zorder=2)
king.boundary.plot(ax=ax,color='#202a30',linewidth=2.0,zorder=3)
# Sites are overlaid only as locations, not PM estimates.
ax.scatter(pts.geometry.x,pts.geometry.y,marker='o',s=52,facecolor='#fff',edgecolor='#111',linewidth=1.15,zorder=5)
site_offsets={30:(10,10),57:(-30,-10),69:(10,-14),80:(16,2)}
for row in pts.itertuples():
    dx,dy=site_offsets.get(int(row.site_num),(8,8))
    ax.annotate(str(int(row.site_num)),(row.geometry.x,row.geometry.y),xytext=(dx,dy),textcoords='offset points',
                fontsize=8,weight='bold',color='#111',zorder=6,
                bbox=dict(boxstyle='round,pad=.15',fc='white',ec='none',alpha=.9),
                arrowprops=dict(arrowstyle='-',color='#222',lw=.65))
for geoid in ['53033','53053','53035','53061','53067']:
    row=nearby[nearby.GEOID.astype(str)==geoid]
    if len(row):
        pt=row.geometry.iloc[0].representative_point()
        ax.text(pt.x,pt.y,row.NAME.iloc[0],ha='center',va='center',fontsize=8,
                color='#30383c',zorder=4,bbox=dict(fc='white',ec='none',alpha=.6,pad=1))
handles=[Line2D([0],[0],marker='s',linestyle='none',markersize=9,markerfacecolor=c,
                markeredgecolor='none',label=l) for c,l in zip(group_colors,group_labels)]
handles.append(Line2D([0],[0],marker='o',linestyle='none',markersize=7,markerfacecolor='white',
                      markeredgecolor='#111',label='Recorded PM₂.₅ site (site_num)'))
ax.legend(handles=handles,loc='lower left',frameon=True,framealpha=.95,fontsize=8,title='Land cover classes',title_fontsize=9)
ax.text(.98,.02,'Land-cover colors describe surface classes, not air quality. White = NoData / outside raster.',
        transform=ax.transAxes,ha='right',va='bottom',fontsize=8,
        bbox=dict(boxstyle='round,pad=.35',fc='white',ec='#65747c',alpha=.95),zorder=8)
ax.set_xlim(extent[0],extent[2]); ax.set_ylim(extent[1],extent[3]); ax.set_aspect('equal')
ax.set_xlabel('NAD83 / Conus Albers easting (m)'); ax.set_ylabel('NAD83 / Conus Albers northing (m)')
ax.set_title('Land-cover context around 2024 PM₂.₅ sites | King County region',loc='left',fontsize=14,weight='bold',pad=13)
ax.text(0,1.01,'Same extent and projection as monitor map; county boundaries and site markers provide geographic context only.',
        transform=ax.transAxes,fontsize=9,color='#41494e',va='bottom')
fig.savefig(OUT/'landcover_context_map.png',dpi=220,bbox_inches='tight'); plt.close(fig)

# Save a concise evidence/validation record beside the deliverables.
print('rows King 2024:',len(king_2024),'selected valid rows:',len(sel))
print('mapped sites:',len(summary),'ids:',summary.site_num.tolist(),'units:',summary.units.iloc[0])
print(summary[['site_num','poc','n_observations','mean_pm25','first_date','last_date']].to_string(index=False))
print('map extent EPSG:5070:',tuple(round(v,1) for v in extent),'raster display shape:',raw.shape)
print('raster codes present in crop:',sorted(int(v) for v in np.unique(raw) if v != (nodata if nodata is not None else -9999)))
