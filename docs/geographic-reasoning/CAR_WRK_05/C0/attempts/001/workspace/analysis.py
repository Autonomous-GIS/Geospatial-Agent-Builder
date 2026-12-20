#!/usr/bin/env python3
"""Build coordinated 2024 King County PM2.5 and land-cover context maps.
Inputs are read-only files under AGENT_DATA_DIR; outputs go to AGENT_WORKSPACE.
Site values: retain one record per POC/site-day (largest observation_count), average POCs
within site-day, then average available site-days in 2024. No spatial interpolation.
"""
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
from mpl_toolkits.axes_grid1.inset_locator import inset_axes

DATA=os.environ['AGENT_DATA_DIR']; OUT=os.environ['AGENT_WORKSPACE']
os.makedirs(OUT,exist_ok=True)
PM=os.path.join(DATA,'pm25_daily.csv')
COUNTIES=os.path.join(DATA,'counties.geojson')
LAND=os.path.join(DATA,'landcover_wa.tif')

# King County, Washington; use all supplied 2024 records in the daily-mean field.
# Source sample durations are retained in the CSV because durations vary by POC/site.
df=pd.read_csv(PM)
df['date_local']=pd.to_datetime(df['date_local'],errors='coerce')
d=df[(df.state_fips==53)&(df.county_fips==33)&(df.date_local.dt.year==2024)].copy()
if d.empty: raise ValueError('No matching 2024 King County observations')
# Coordinate/site identity. Some POC/date pairs contain parallel hourly and
# block-average summaries of the same data. Keep the row with most observations
# (tie: prefer 1 HOUR, then 24 HOUR, then 24-HR BLK AVG) to avoid double-counting.
site_coords=d.groupby('site_num')[['latitude','longitude']].nunique()
if (site_coords>1).any().any(): raise ValueError('Site number has inconsistent coordinates')
rank={'1 HOUR':0,'24 HOUR':1,'24-HR BLK AVG':2}
d['_duration_rank']=d.sample_duration.map(rank).fillna(9)
d=d.sort_values(['observation_count','_duration_rank'],ascending=[False,True])
pocday=d.drop_duplicates(['site_num','poc','date_local'],keep='first').copy()
daily=(pocday.groupby(['site_num','latitude','longitude','date_local'],as_index=False)
         .agg(daily_pm25=('pm25_daily_mean','mean'),poc_count=('poc','nunique')))
summary=(daily.groupby(['site_num','latitude','longitude'],as_index=False)
         .agg(annual_site_day_mean=('daily_pm25','mean'),valid_days=('daily_pm25','count'),
              first_date=('date_local','min'),last_date=('date_local','max'),
              max_pocs_on_day=('poc_count','max')))
summary['source_duration_types']=summary.site_num.map(pocday.groupby('site_num').sample_duration.apply(lambda x: '; '.join(sorted(set(x.astype(str))))))
summary['units']='µg/m³'
summary['value_method']='Within each site-day, highest-observation_count row per POC; then mean across POCs and available site-days'
summary['site_label']=summary.site_num.astype(str)
summary['display_value_1dp']=summary.annual_site_day_mean.round(1)
summary.to_csv(os.path.join(OUT,'mapped_values.csv'),index=False,date_format='%Y-%m-%d',float_format='%.6f')

counties=gpd.read_file(COUNTIES)
king=counties[(counties.STATEFP.astype(str).str.zfill(2)=='53') &
              (counties.COUNTYFP.astype(str).str.zfill(3)=='033')].to_crs('EPSG:5070')
wa=counties[counties.STATEFP.astype(str).str.zfill(2)=='53'].to_crs('EPSG:5070')
if king.empty: raise ValueError('King County geometry missing')
pts=gpd.GeoDataFrame(summary.copy(),geometry=gpd.points_from_xy(summary.longitude,summary.latitude),crs='EPSG:4326').to_crs('EPSG:5070')

# Coordinated style: same color scale and value key, with neutral county boundary.
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.titlesize':15,'axes.titleweight':'bold'})
fig,ax=plt.subplots(figsize=(10.5,8.4))
wa.boundary.plot(ax=ax,color='#c8cdd1',linewidth=.45,zorder=1)
king.plot(ax=ax,facecolor='#f5f6f6',edgecolor='#333c43',linewidth=1.45,zorder=2)
sc=ax.scatter(pts.geometry.x,pts.geometry.y,c=pts.annual_site_day_mean,cmap='viridis',vmin=0,vmax=10,
              s=105,edgecolor='white',linewidth=1.1,zorder=5)
# City-center zoom makes the close monitoring locations and site labels readable.
axins=inset_axes(ax,width='42%',height='38%',loc='upper left',borderpad=1.1)
king.boundary.plot(ax=axins,color='#5c6469',linewidth=.6,zorder=1)
axins.scatter(pts.geometry.x,pts.geometry.y,c=pts.annual_site_day_mean,cmap='viridis',vmin=0,vmax=10,
              s=105,edgecolor='white',linewidth=1.1,zorder=3)
# Deliberately spread labels around the cluster; leader lines indicate exact point.
label_offsets={30:(-26,16),57:(-28,-17),69:(22,-2),80:(15,19)}
for _,r in pts.iterrows():
    dx,dy=label_offsets.get(int(r.site_num),(10,10))
    text=f"Site {int(r.site_num)}  {r.annual_site_day_mean:.1f}"
    axins.annotate(text,(r.geometry.x,r.geometry.y),xytext=(dx,dy),textcoords='offset points',
                   fontsize=8,ha='center',va='center',
                   arrowprops=dict(arrowstyle='-',color='#263238',lw=.7),
                   bbox=dict(boxstyle='round,pad=.2',fc='white',ec='#b9c1c5',alpha=.94),zorder=4)
xmin,xmax=pts.geometry.x.min(),pts.geometry.x.max(); ymin,ymax=pts.geometry.y.min(),pts.geometry.y.max()
pad=max(10000,(xmax-xmin)*.75,(ymax-ymin)*.75)
axins.set_xlim(xmin-pad,xmax+pad); axins.set_ylim(ymin-pad,ymax+pad)
axins.set_title('Seattle-area sites (zoom)',fontsize=9,weight='bold',pad=3)
axins.set_xticks([]); axins.set_yticks([]); axins.set_xlabel(''); axins.set_ylabel('')
for s in axins.spines.values(): s.set_color('#555'); s.set_linewidth(1.1)
# Full-county extent, preserving visible gaps beyond the urban cluster.
b=king.total_bounds; margin=12000
ax.set_xlim(b[0]-margin,b[2]+margin); ax.set_ylim(b[1]-margin,b[3]+margin)
ax.set_aspect('equal'); ax.set_axis_off()
fig.suptitle('Recorded 2024 PM₂.₅ monitoring | King County, Washington',x=.5,y=.965,fontsize=16,weight='bold')
ax.text(.01,.01,'Markers = monitoring locations; labels show site number and 2024 mean (µg/m³).\n'
        'No surface interpolation: blank areas are unmonitored here, not pollution-free.',
        transform=ax.transAxes,ha='left',va='bottom',fontsize=9,
        bbox=dict(boxstyle='round,pad=.45',fc='white',ec='#b9c1c5',alpha=.96),zorder=8)
cbar=fig.colorbar(sc,ax=ax,fraction=.035,pad=.02,shrink=.68)
cbar.set_label('Mean of available daily PM₂.₅ means (µg/m³)')
cbar.set_ticks([0,2,4,6,8,10])
fig.text(.01,.012,'Source: supplied pm25_daily.csv (2024; source durations retained in CSV); county boundaries: counties.geojson.',fontsize=7.5,color='#4d555a')
fig.savefig(os.path.join(OUT,'monitor_map.png'),dpi=220,bbox_inches='tight',facecolor='white'); plt.close(fig)

# Categorical land cover; crop to a 45 km buffer around King County in raster CRS.
with rasterio.open(LAND) as src:
    king_src=king.to_crs(src.crs)
    bb=king_src.total_bounds; margin=45000
    bounds=(bb[0]-margin,bb[1]-margin,bb[2]+margin,bb[3]+margin)
    win=from_bounds(*bounds,transform=src.transform).round_offsets().round_lengths()
    win=win.intersection(rasterio.windows.Window(0,0,src.width,src.height))
    arr=src.read(1,window=win)
    trans=src.window_transform(win)
    ext=(trans.c,trans.c+trans.a*arr.shape[1],trans.f+trans.e*arr.shape[0],trans.f)
    nodata=src.nodata
# Standard NLCD-style codes: developed classes explicitly separated; raster has no embedded legend.
classes=[11,12,21,22,23,24,31,41,42,43,52,71,81,82,90,95]
labels={11:'Open water (11)',12:'Perennial ice/snow (12)',21:'Developed, open space (21)',
22:'Developed, low intensity (22)',23:'Developed, medium intensity (23)',24:'Developed, high intensity (24)',
31:'Barren (31)',41:'Deciduous forest (41)',42:'Evergreen forest (42)',43:'Mixed forest (43)',
52:'Shrub/scrub (52)',71:'Grassland/herbaceous (71)',81:'Pasture/hay (81)',82:'Cultivated crops (82)',
90:'Woody wetlands (90)',95:'Emergent herbaceous wetlands (95)'}
colors={11:'#9ecae1',12:'#f7f7f7',21:'#f3e79b',22:'#f4bd61',23:'#ef8a47',24:'#cc3d3d',
31:'#c7b9a5',41:'#4c956c',42:'#276749',43:'#83b271',52:'#b5a642',71:'#c8d98b',81:'#d6cda1',82:'#ad9156',90:'#4c9aa8',95:'#83c5be'}
cmap=ListedColormap([colors[c] for c in classes]); bounds_cls=[0]+[c+.5 for c in classes]
# Direct mapping to category colors using boundary bins around each integer code.
levels=np.arange(0,97,1)
full_colors=['#ffffff']*97
for c in classes: full_colors[c]=colors[c]
catmap=ListedColormap(full_colors); norm=BoundaryNorm(np.arange(-.5,97.5,1),catmap.N)
plotarr=arr.astype(float)
if nodata is not None: plotarr[arr==nodata]=np.nan
fig,ax=plt.subplots(figsize=(11,8.3))
ax.imshow(plotarr,extent=(ext[0],ext[1],ext[2],ext[3]),origin='upper',cmap=catmap,norm=norm,
          interpolation='nearest',zorder=0)
wa.to_crs('EPSG:5070').boundary.plot(ax=ax,color='#8b9296',linewidth=.55,zorder=2)
king.boundary.plot(ax=ax,color='#202a30',linewidth=1.65,zorder=3)
ax.scatter(pts.geometry.x,pts.geometry.y,c=pts.annual_site_day_mean,cmap='viridis',vmin=0,vmax=10,
           s=76,edgecolor='white',linewidth=.9,zorder=5)
b=king.total_bounds
ax.set_xlim(b[0]-margin,b[2]+margin); ax.set_ylim(b[1]-margin,b[3]+margin); ax.set_aspect('equal')
ax.set_axis_off()
fig.suptitle('Developed-land context around King County monitoring sites',x=.5,y=.965,fontsize=16,weight='bold')
# Two-part legend preserves the distinction among four developed intensities.
handles=[Patch(facecolor=colors[c],edgecolor='white',label=labels[c]) for c in classes]
leg=ax.legend(handles=handles,title='Land-cover class (raster code)',loc='lower left',ncol=2,
              fontsize=7.3,title_fontsize=8,frameon=True,framealpha=.96,borderpad=.6,
              labelspacing=.35,handlelength=1.1,columnspacing=.8)
ax.add_artist(leg)
sm=plt.cm.ScalarMappable(cmap='viridis',norm=plt.Normalize(0,10)); sm.set_array([])
cb=fig.colorbar(sm,ax=ax,fraction=.03,pad=.02,shrink=.58); cb.set_label('2024 mean PM₂.₅ (µg/m³)',fontsize=8); cb.ax.tick_params(labelsize=7)
fig.text(.01,.012,'Raster classes shown categorically (not pollution estimates); King County outlined in dark gray. '
         'PM₂.₅ markers are the same observed site values as the companion map.',fontsize=7.5,color='#4d555a')
fig.savefig(os.path.join(OUT,'landcover_context_map.png'),dpi=220,bbox_inches='tight',facecolor='white'); plt.close(fig)
print(f'Wrote maps and {len(summary)} mapped site values; observations={len(d)}, site-day means={len(daily)}')
