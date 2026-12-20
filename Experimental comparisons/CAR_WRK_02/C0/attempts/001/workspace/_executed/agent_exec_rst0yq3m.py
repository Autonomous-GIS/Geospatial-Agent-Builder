import os, json, pandas as pd, geopandas as gpd, matplotlib.pyplot as plt, numpy as np
from shapely.geometry import shape
from pyproj import Transformer
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable

work=os.environ['AGENT_WORKSPACE']; data=os.environ['AGENT_DATA_DIR']; os.makedirs(work,exist_ok=True)
# Read and subset source records
raw=pd.read_csv(os.path.join(data,'pm25_daily.csv'))
raw['date_local']=pd.to_datetime(raw['date_local'], errors='coerce')
raw=raw[(raw.state_fips==12)&raw.date_local.dt.year.isin([2023,2024])].copy()
# Restrict to explicit 24-hour sample durations to avoid duplicate hourly-derived daily summaries.
raw=raw[raw.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])].copy()
raw['year']=raw.date_local.dt.year
# County reference and geometries
j=json.load(open(os.path.join(data,'counties.geojson')))
features=[f for f in j['features'] if f['properties'].get('STATEFP')=='12']
counties=gpd.GeoDataFrame([f['properties'] for f in features],geometry=[shape(f['geometry']) for f in features],crs='EPSG:4326')
county_names={int(r['COUNTYFP']):r['NAME'] for _,r in counties.iterrows()}
# Site-day mean makes each calendar day equally weighted regardless of co-located POCs or durations.
site_keys=['year','county_fips','site_num']
daily=raw.groupby(site_keys+['date_local'],as_index=False).agg(
    daily_site_mean=('pm25_daily_mean','mean'), latitude=('latitude','median'), longitude=('longitude','median'),
    n_measurements=('pm25_daily_mean','size'))
# Annual site statistics
site_year=daily.groupby(site_keys,as_index=False).agg(
    annual_mean_pm25_ug_m3=('daily_site_mean','mean'), n_site_days=('daily_site_mean','size'),
    latitude=('latitude','median'), longitude=('longitude','median'), total_source_records=('n_measurements','sum'))
site_year['county_fips']=site_year.county_fips.astype(int)
site_year['county_name']=site_year.county_fips.map(county_names)
# number of distinct POCs represented at site-year
pocs=raw.groupby(site_keys).poc.nunique().rename('n_pocs').reset_index()
site_year=site_year.merge(pocs,on=site_keys,how='left')
site_year['site_id']=site_year.apply(lambda r:f"12-{int(r.county_fips):03d}-{int(r.site_num):04d}",axis=1)
site_year=site_year[['year','site_id','county_name','county_fips','site_num','latitude','longitude','annual_mean_pm25_ug_m3','n_site_days','n_pocs','total_source_records']].sort_values(['year','county_fips','site_num'])
site_year.to_csv(os.path.join(work,'mapped_sites.csv'),index=False,float_format='%.5f')

# Project boundaries/sites to Florida Albers (meters)
crs_map='EPSG:3086'
cmap_counties=counties.to_crs(crs_map)
transformer=Transformer.from_crs('EPSG:4326',crs_map,always_xy=True)
allx,ally=transformer.transform(site_year.longitude.to_numpy(),site_year.latitude.to_numpy())
site_year['x']=allx; site_year['y']=ally
bounds=cmap_counties.total_bounds
padx=(bounds[2]-bounds[0])*0.035; pady=(bounds[3]-bounds[1])*0.035
norm=Normalize(vmin=4,vmax=10,clip=True)
for year in [2023,2024]:
    ss=site_year[site_year.year==year]
    fig,ax=plt.subplots(figsize=(9,10), facecolor='#fbfcfe')
    ax.set_facecolor('#fbfcfe')
    cmap_counties.plot(ax=ax,facecolor='#f2f5f7',edgecolor='#b9c4cc',linewidth=.48,zorder=1)
    scat=ax.scatter(ss.x,ss.y,c=ss.annual_mean_pm25_ug_m3,cmap='viridis',norm=norm,
                    s=77,edgecolors='#172b3a',linewidths=.75,zorder=3)
    ax.set_xlim(bounds[0]-padx,bounds[2]+padx); ax.set_ylim(bounds[1]-pady,bounds[3]+pady)
    ax.set_aspect('equal'); ax.axis('off')
    fig.subplots_adjust(left=.05,right=.87,bottom=.12,top=.83)
    fig.text(.09,.94,'FLORIDA  |  PM₂.₅ MONITORING',fontsize=10.5,fontweight='bold',color='#496273',ha='left')
    fig.text(.09,.895,str(year),fontsize=29,fontweight='bold',color='#102b3e',ha='left')
    fig.text(.09,.862,'Annual mean of reported daily PM₂.₅ observations  ·  µg/m³',fontsize=11,color='#455d6b',ha='left')
    cax=fig.add_axes([.89,.31,.025,.38])
    cb=fig.colorbar(ScalarMappable(norm=norm,cmap='viridis'),cax=cax)
    cb.set_ticks([4,6,8,10]); cb.set_label('Annual site mean (µg/m³)',fontsize=10,labelpad=10,color='#263d4b')
    cb.ax.tick_params(labelsize=9,colors='#263d4b'); cb.outline.set_edgecolor('#aab7c0')
    fig.text(.09,.075,f'{len(ss)} monitoring sites',fontsize=11,fontweight='bold',color='#18394d',ha='left')
    fig.text(.09,.05,'Circle = one site-year; county boundaries shown for orientation. Shared color scale across years.',fontsize=9,color='#586d79',ha='left')
    fig.text(.09,.027,'Source: supplied daily PM₂.₅ file. Site-day means averaged across 24-hour POCs; no completeness threshold applied.',fontsize=8.2,color='#687b86',ha='left')
    out=os.path.join(work,f'fl_pm25_{year}.png')
    fig.savefig(out,dpi=220,bbox_inches='tight',facecolor=fig.get_facecolor())
    plt.close(fig)
print('wrote',[(f,os.path.getsize(os.path.join(work,f))) for f in ['fl_pm25_2023.png','fl_pm25_2024.png','mapped_sites.csv']])
print(site_year.groupby('year').agg(sites=('site_id','size'),mean_site_value=('annual_mean_pm25_ug_m3','mean'),min=('annual_mean_pm25_ug_m3','min'),max=('annual_mean_pm25_ug_m3','max')).to_string())