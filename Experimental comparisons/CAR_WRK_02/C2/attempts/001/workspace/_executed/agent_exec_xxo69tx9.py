import pandas as pd, numpy as np, geopandas as gpd, matplotlib
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
from pathlib import Path
import os, json

root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
raw=pd.read_csv(root/'pm25_daily.csv')
fl=raw.loc[raw.state_fips.eq(12)].copy()
fl['date']=pd.to_datetime(fl.date_local,errors='coerce')
fl=fl.loc[fl.date.dt.year.isin([2023,2024])].copy()
fl['year']=fl.date.dt.year
# The 1-HOUR daily aggregates are co-reported with 24-HR BLK AVG values for same monitor/date;
# use the explicit 24-hour categories only, avoiding a second representation of the same dates.
keep={'24-HR BLK AVG','24 HOUR'}
use=fl.loc[fl.sample_duration.isin(keep)].copy()
assert set(use.sample_duration.unique())==keep
assert use.units.nunique()==1 and use.units.iloc[0]=='Micrograms/cubic meter (LC)'
site_keys=['state_fips','county_fips','site_num']
# Collapse records for multiple POCs at a site on a date, then compute equally weighted mean across reported days.
site_day=(use.groupby(['year']+site_keys+['date'],as_index=False)
    .agg(daily_mean_pm25=('pm25_daily_mean','mean'), latitude=('latitude','first'), longitude=('longitude','first'),
         poc_count_day=('poc','nunique'), valid_24h_records=('pm25_daily_mean','size')))
annual=(site_day.groupby(['year']+site_keys,as_index=False)
    .agg(annual_mean_pm25_ug_m3=('daily_mean_pm25','mean'),valid_days=('date','nunique'),
         valid_24h_records=('valid_24h_records','sum'),poc_count=('poc_count_day','max'),
         first_observation_date=('date','min'),last_observation_date=('date','max'),
         latitude=('latitude','first'),longitude=('longitude','first')))
# Input checks: stable site coordinates and valid positive finite concentrations
assert np.isfinite(use[['latitude','longitude','pm25_daily_mean']].to_numpy()).all()
assert use.pm25_daily_mean.ge(0).all()
assert use.groupby(site_keys)[['latitude','longitude']].nunique().max().max()==1
assert annual.groupby(['year']+site_keys).size().max()==1
# Add county labels using explicit GEOID join; all county IDs must match.
counties=gpd.read_file(root/'counties.geojson')
counties['GEOID']=counties.GEOID.astype(str).str.zfill(5)
fl_counties=counties.loc[counties.GEOID.str.startswith('12')].copy()
assert len(fl_counties)==67 and fl_counties.GEOID.nunique()==67
annual['GEOID']=annual.state_fips.astype(str).str.zfill(2)+annual.county_fips.astype(str).str.zfill(3)
name_map=fl_counties.set_index('GEOID')['NAME']
annual['county_name']=annual.GEOID.map(name_map)
assert annual.county_name.notna().all()
annual['site_id']=annual.GEOID+'-'+annual.site_num.astype(str)
annual['units']='µg/m³ (LC)'
annual['source_durations']='24-HR BLK AVG; 24 HOUR'
# Export with columns intentionally curated.
outcols=['year','site_id','state_fips','county_fips','county_name','site_num','latitude','longitude','annual_mean_pm25_ug_m3','units','valid_days','valid_24h_records','poc_count','first_observation_date','last_observation_date','source_durations']
annual=annual[outcols].sort_values(['year','county_fips','site_num']).reset_index(drop=True)
annual.to_csv(ws/'mapped_sites.csv',index=False,float_format='%.6f',date_format='%Y-%m-%d')

# Verify coordinate assignments spatially against supplied Florida counties.
pts=gpd.GeoDataFrame(annual,geometry=gpd.points_from_xy(annual.longitude,annual.latitude),crs='EPSG:4326')
fl_union=fl_counties.geometry.union_all()
assert pts.geometry.within(fl_union).all()
# Same map CRS and extent for both years.
map_crs='EPSG:3086' # NAD83 / Florida GDL Albers
fl_map=fl_counties.to_crs(map_crs)
pts_map=pts.to_crs(map_crs)
bounds=fl_map.total_bounds
xpad=(bounds[2]-bounds[0])*0.035; ypad=(bounds[3]-bounds[1])*0.035
xlim=(bounds[0]-xpad,bounds[2]+xpad); ylim=(bounds[1]-ypad,bounds[3]+ypad)
norm=Normalize(vmin=0,vmax=10,clip=True)
cmap=plt.get_cmap('YlOrRd')
# Same figure geometry, axes bounds, colors and scale in each exported map.
for yr in [2023,2024]:
    sel=pts_map.loc[pts_map.year.eq(yr)]
    fig=plt.figure(figsize=(7.4,8.1),facecolor='white')
    ax=fig.add_axes([0.045,0.105,0.91,0.77])
    ax.set_facecolor('#f7f8fa')
    fl_map.plot(ax=ax,facecolor='#fbfbfa',edgecolor='#b8c0c8',linewidth=0.48,zorder=1)
    # State outline emphasis over county lines
    fl_map.dissolve().boundary.plot(ax=ax,color='#65717b',linewidth=1.0,zorder=2)
    sel.plot(ax=ax,column='annual_mean_pm25_ug_m3',cmap=cmap,norm=norm,markersize=53,
             edgecolor='white',linewidth=0.85,alpha=0.96,zorder=3)
    ax.set_xlim(xlim); ax.set_ylim(ylim); ax.set_aspect('equal'); ax.set_axis_off()
    n=len(sel); daymin=int(sel.valid_days.min()); daymax=int(sel.valid_days.max())
    fig.text(0.075,0.955,'FLORIDA  •  PM₂.₅ MONITORING',ha='left',va='top',fontsize=10.5,
             color='#52606b',fontweight='bold')
    fig.text(0.075,0.916,str(yr),ha='left',va='top',fontsize=25,color='#17232d',fontweight='bold')
    fig.text(0.075,0.878,'Annual mean of available daily 24-hour observations',ha='left',va='top',fontsize=11.2,color='#303b44')
    fig.text(0.075,0.849,f'{n} monitoring sites  ·  {daymin}–{daymax} observed days per site',ha='left',va='top',fontsize=9.2,color='#59656f')
    sm=ScalarMappable(norm=norm,cmap=cmap); sm.set_array([])
    cax=fig.add_axes([0.20,0.055,0.60,0.022])
    cb=fig.colorbar(sm,cax=cax,orientation='horizontal',ticks=[0,2,4,6,8,10])
    cb.set_label('Site annual mean PM₂.₅ (µg/m³, LC)',fontsize=9,labelpad=5,color='#303b44')
    cb.ax.tick_params(labelsize=8,length=0,pad=3,colors='#4b5862')
    cb.outline.set_visible(False)
    fig.text(0.5,0.018,'County outlines are for geographic reference; points represent monitoring sites.',ha='center',va='bottom',fontsize=8,color='#65717b')
    fig.savefig(ws/f'fl_pm25_{yr}.png',dpi=220,facecolor='white')
    plt.close(fig)

print('packages',{'geopandas':gpd.__version__,'pandas':pd.__version__,'matplotlib':matplotlib.__version__})
print('summary',annual.groupby('year').agg(sites=('site_id','count'),mean=('annual_mean_pm25_ug_m3','mean'),min=('annual_mean_pm25_ug_m3','min'),max=('annual_mean_pm25_ug_m3','max'),min_days=('valid_days','min'),max_days=('valid_days','max')).to_dict('index'))
print('mapped site-year rows',len(annual),'unique IDs/year',annual.groupby('year').site_id.nunique().to_dict())
print('common locations',len(set(annual.query('year==2023').site_id)&set(annual.query('year==2024').site_id)))
print('files',[(x.name,x.stat().st_size) for x in ws.iterdir() if x.is_file()])