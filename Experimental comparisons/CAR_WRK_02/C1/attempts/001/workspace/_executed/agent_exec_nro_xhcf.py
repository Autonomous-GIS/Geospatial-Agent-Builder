import os, pandas as pd, numpy as np, geopandas as gpd, matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
from pathlib import Path
from shapely.geometry import shape

root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE']); out.mkdir(parents=True,exist_ok=True)
raw=pd.read_csv(root/'pm25_daily.csv')
raw['date_local']=pd.to_datetime(raw['date_local'],errors='coerce')
raw=raw[(raw['state_fips']==12)&raw['date_local'].dt.year.isin([2023,2024])].copy()
raw['year']=raw['date_local'].dt.year
# Site identity is state/county/site; POCs are combined at a site-date before calculating annual mean.
site=['state_fips','county_fips','site_num']
assert raw[site+['latitude','longitude']].notna().all().all()
coordcheck=raw.groupby(site).agg(lat_n=('latitude','nunique'),lon_n=('longitude','nunique'))
assert (coordcheck[['lat_n','lon_n']].max().max()==1), 'Site coordinate inconsistency'
# Daily mean per site gives each date equal annual weight despite mixed sampling frequencies.
daily=raw.groupby(['year']+site+['date_local'],as_index=False).agg(
    daily_site_pm25=('pm25_daily_mean','mean'),
    measurements_that_day=('pm25_daily_mean','count'))
annual=daily.groupby(['year']+site,as_index=False).agg(
    annual_mean_pm25_ug_m3=('daily_site_pm25','mean'),
    observed_days=('date_local','nunique'),
    measurement_records=('measurements_that_day','sum'))
annual['poc_count']=raw.groupby(['year']+site)['poc'].nunique().values
coords=raw.groupby(site,as_index=False).agg(latitude=('latitude','first'),longitude=('longitude','first'))
annual=annual.merge(coords,on=site,validate='many_to_one')
# county reference
counties=gpd.read_file(root/'counties.geojson')
counties=counties[counties['STATEFP'].astype(str).str.zfill(2)=='12'].copy()
counties['county_fips']=counties['COUNTYFP'].astype(str).str.zfill(3)
counties['county_name']=counties['NAME']
county_lookup=counties[['county_fips','county_name']].drop_duplicates()
annual['county_fips']=annual['county_fips'].astype(int).astype(str).str.zfill(3)
annual=annual.merge(county_lookup,on='county_fips',how='left',validate='many_to_one')
assert annual['county_name'].notna().all()
annual['state_fips']=annual['state_fips'].astype(int).astype(str).str.zfill(2)
annual['site_id']=annual['state_fips']+annual['county_fips']+'-'+annual['site_num'].astype(int).astype(str).str.zfill(4)
annual=annual[['year','site_id','state_fips','county_fips','county_name','site_num','latitude','longitude','annual_mean_pm25_ug_m3','observed_days','measurement_records','poc_count']].sort_values(['year','county_fips','site_num'])
annual['annual_mean_pm25_ug_m3']=annual['annual_mean_pm25_ug_m3'].round(3)
annual.to_csv(out/'mapped_sites.csv',index=False,float_format='%.6f')

# Florida counties and stations share one projected CRS and map extent.
fl_counties=counties.to_crs('EPSG:3086')
# use geospatially consistent coordinates sourced with each monitoring record
pts=gpd.GeoDataFrame(annual.copy(),geometry=gpd.points_from_xy(annual.longitude,annual.latitude),crs='EPSG:4326').to_crs('EPSG:3086')
# Shared continuous scale across both annual maps; sampled station means fall within its limits.
vmin,vmax=5.0,10.0
cmap=plt.get_cmap('YlOrRd')
norm=Normalize(vmin=vmin,vmax=vmax,clip=True)

for year in [2023,2024]:
    d=pts[pts.year==year]
    n=len(d); avg=d.annual_mean_pm25_ug_m3.mean(); lo=d.annual_mean_pm25_ug_m3.min(); hi=d.annual_mean_pm25_ug_m3.max()
    fig=plt.figure(figsize=(8.2,9.4),facecolor='#fbfcfd')
    ax=fig.add_axes([.075,.14,.85,.72])
    ax.set_facecolor('#fbfcfd')
    fl_counties.plot(ax=ax,facecolor='#f0f3f4',edgecolor='#bcc6cb',linewidth=.55,zorder=1)
    d.plot(ax=ax,column='annual_mean_pm25_ug_m3',cmap=cmap,norm=norm,markersize=39,
           edgecolor='white',linewidth=.8,marker='o',zorder=3)
    # tight consistent geometry extent with modest margin
    xmin,ymin,xmax,ymax=fl_counties.total_bounds
    dx=xmax-xmin; dy=ymax-ymin
    ax.set_xlim(xmin-dx*.035,xmax+dx*.035); ax.set_ylim(ymin-dy*.035,ymax+dy*.035)
    ax.set_aspect('equal'); ax.set_axis_off()
    fig.text(.075,.947,'FLORIDA  /  AIR QUALITY',fontsize=10.2,fontweight='bold',color='#586a73',ha='left',va='top')
    fig.text(.075,.912,'PM₂.₅ monitoring observations',fontsize=21,fontweight='bold',color='#182a33',ha='left',va='top')
    fig.text(.075,.875,f'{year} annual mean by monitoring site',fontsize=13,color='#41545e',ha='left',va='top')
    fig.text(.075,.841,f'{n} sites  •  site means {lo:.1f}–{hi:.1f} µg/m³  •  unweighted site average {avg:.1f} µg/m³',fontsize=9.5,color='#586a73',ha='left',va='top')
    sm=ScalarMappable(norm=norm,cmap=cmap); sm.set_array([])
    cax=fig.add_axes([.19,.105,.62,.018])
    cb=fig.colorbar(sm,cax=cax,orientation='horizontal',ticks=np.arange(5,10.1,1))
    cb.set_label('Annual site mean PM₂.₅ (µg/m³)',fontsize=9,labelpad=5,color='#263942')
    cb.ax.tick_params(labelsize=8,length=2,color='#65757d',labelcolor='#41545e')
    cb.outline.set_visible(False)
    fig.text(.075,.065,'Dots mark monitoring sites; county lines provide geographic context. Same color scale on both maps.',fontsize=8.3,color='#52636b',ha='left',va='top')
    fig.text(.075,.041,'Site means average daily site values across observed days; no spatial interpolation. See map_methods.md.',fontsize=8.3,color='#52636b',ha='left',va='top')
    fig.savefig(out/f'fl_pm25_{year}.png',dpi=300,facecolor=fig.get_facecolor())
    plt.close(fig)

print('written',[(p.name,p.stat().st_size) for p in out.iterdir() if p.is_file()])
print('rows',len(annual),'per year',annual.groupby('year').size().to_dict(),'means',annual.groupby('year').annual_mean_pm25_ug_m3.mean().round(3).to_dict(),'range',annual.groupby('year').annual_mean_pm25_ug_m3.agg(['min','max']).round(3).to_dict())
