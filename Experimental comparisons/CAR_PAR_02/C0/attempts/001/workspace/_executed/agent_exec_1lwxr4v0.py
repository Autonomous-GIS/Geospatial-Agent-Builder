import os, json, numpy as np, pandas as pd, geopandas as gpd
from shapely.geometry import shape
from pyproj import Transformer
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
from matplotlib.lines import Line2D

work=os.environ['AGENT_WORKSPACE']; data=os.environ['AGENT_DATA_DIR']
os.makedirs(work,exist_ok=True)
# Read only needed columns
p=os.path.join(data,'pm25_daily.csv')
df=pd.read_csv(p,usecols=['state_fips','county_fips','site_num','poc','latitude','longitude','date_local','pm25_daily_mean','units','sample_duration'])
df['date_local']=pd.to_datetime(df['date_local'],errors='coerce')
df=df[(df.state_fips==53)&(df.date_local.dt.year==2024)].copy()
df['pm25_daily_mean']=pd.to_numeric(df.pm25_daily_mean,errors='coerce')
df=df.dropna(subset=['pm25_daily_mean','latitude','longitude','site_num','county_fips'])
# Physical monitor key; collapse duplicate POCs within each calendar day, then equally average observed days
keys=['state_fips','county_fips','site_num','latitude','longitude']
daily=(df.groupby(keys+['date_local'],as_index=False).agg(daily_site_mean=('pm25_daily_mean','mean')))
annual=(daily.groupby(keys,as_index=False).agg(annual_mean_pm25=('daily_site_mean','mean'),observed_days=('date_local','nunique'),first_observed=('date_local','min'),last_observed=('date_local','max')))
rawcounts=df.groupby(keys,as_index=False).agg(record_count=('pm25_daily_mean','size'),poc_values=('poc',lambda s:', '.join(map(str,sorted(set(s.dropna().astype(int))))),duration_types=('sample_duration',lambda s:', '.join(sorted(set(s.dropna().astype(str))))))
site=annual.merge(rawcounts,on=keys)
# County names from provided GeoJSON
j=json.load(open(os.path.join(data,'counties.geojson')))
wa_features=[f for f in j['features'] if f['properties'].get('STATEFP')=='53']
wa=gpd.GeoDataFrame([f['properties'] for f in wa_features],geometry=[shape(f['geometry']) for f in wa_features],crs='EPSG:4326')
county_names=wa[['COUNTYFP','NAME']].rename(columns={'COUNTYFP':'county_fips_str','NAME':'county_name'})
site['county_fips_str']=site.county_fips.astype(int).map(lambda x:f'{x:03d}')
site=site.merge(county_names,on='county_fips_str',how='left')
site['site_id']=site.apply(lambda r:f"53-{int(r.county_fips):03d}-{int(r.site_num):04d}",axis=1)
site=site.sort_values(['county_fips','site_num']).reset_index(drop=True)
# CSV ordered, tidy and rounded sensibly
outcols=['site_id','state_fips','county_fips','county_name','site_num','latitude','longitude','annual_mean_pm25','observed_days','record_count','poc_values','duration_types','first_observed','last_observed']
site['annual_mean_pm25']=site.annual_mean_pm25.round(3)
site['latitude']=site.latitude.round(6); site['longitude']=site.longitude.round(6)
site['first_observed']=site.first_observed.dt.strftime('%Y-%m-%d');site['last_observed']=site.last_observed.dt.strftime('%Y-%m-%d')
site[outcols].to_csv(os.path.join(work,'mapped_site_values.csv'),index=False)
# Plot projected geography in CONUS Albers
crs='EPSG:5070'
wa_proj=wa.to_crs(crs)
trans=Transformer.from_crs('EPSG:4326',crs,always_xy=True)
site['x'],site['y']=trans.transform(site.longitude.to_numpy(),site.latitude.to_numpy())
fig=plt.figure(figsize=(16,10),facecolor='white')
ax=fig.add_axes([.045,.14,.65,.72])
wa_proj.plot(ax=ax,facecolor='#f3f5f6',edgecolor='#aab5bc',linewidth=.55,zorder=1)
# Color mapping common across both panels
vmin=3.5; vmax=8.5
cmap=plt.get_cmap('viridis'); norm=Normalize(vmin=vmin,vmax=vmax,clip=True)
sc=ax.scatter(site.x,site.y,c=site.annual_mean_pm25,cmap=cmap,norm=norm,s=76,edgecolors='white',linewidths=1.0,zorder=4)
# Statewide context
ax.set_xlim(wa_proj.total_bounds[0]-22000,wa_proj.total_bounds[2]+22000)
ax.set_ylim(wa_proj.total_bounds[1]-18000,wa_proj.total_bounds[3]+18000)
ax.set_aspect('equal'); ax.axis('off')
# detail panel for crowded Puget Sound, bounds in geographic coordinates converted to map CRS
ax2=fig.add_axes([.73,.27,.245,.48])
wa_proj.plot(ax=ax2,facecolor='#f3f5f6',edgecolor='#aab5bc',linewidth=.65,zorder=1)
# geographic bbox around western cluster
xx,yy=trans.transform([-123.10,-121.82], [46.85,48.05])
ax2.set_xlim(min(xx),max(xx));ax2.set_ylim(min(yy),max(yy));ax2.set_aspect('equal');ax2.set_facecolor('white')
ax2.scatter(site.x,site.y,c=site.annual_mean_pm25,cmap=cmap,norm=norm,s=104,edgecolors='white',linewidths=1.1,zorder=4)
# label values in the detail panel, with directional offsets manually spread by sorted position
puget=site[(site.longitude>-123.10)&(site.longitude<-121.82)&(site.latitude>46.85)&(site.latitude<48.05)].copy()
# Offsets in display points, chosen to keep dense Seattle/Tacoma markers readable
# individual positions indexed by site id
manual={
 '53-033-0030':(6,8),'53-033-0057':(-28,11),'53-033-0069':(8,-13),'53-033-0080':(7,13),
 '53-053-0024':(-30,-9),'53-053-0029':(-28,10),'53-053-0031':(7,8),'53-035-0007':(-26,-13),
 '53-061-0022':(8,10),'53-061-1007':(7,-13),'53-061-0020':(-27,9), '53-011-0024':(7,8)
}
for _,r in puget.iterrows():
    dx,dy=manual.get(r.site_id,(6,7))
    ax2.annotate(f"{r.annual_mean_pm25:.1f}",(r.x,r.y),xytext=(dx,dy),textcoords='offset points',fontsize=7.5,color='#17232b',
                 bbox=dict(boxstyle='round,pad=0.15',fc='white',ec='none',alpha=.88),zorder=6,
                 arrowprops=dict(arrowstyle='-',lw=.45,color='#69777f',shrinkA=1,shrinkB=3))
ax2.set_title('Puget Sound detail · labels = site mean',fontsize=10,pad=7,weight='bold',color='#24333b')
ax2.set_xticks([]);ax2.set_yticks([])
for sp in ax2.spines.values(): sp.set_color('#b6c0c6');sp.set_linewidth(.8)
# Main labels: add selected east/central station values to make rural gradient explicit
for _,r in site[~site.site_id.isin(puget.site_id)].iterrows():
    ax.annotate(f"{r.annual_mean_pm25:.1f}",(r.x,r.y),xytext=(5,5),textcoords='offset points',fontsize=8,color='#17232b',
                bbox=dict(boxstyle='round,pad=.15',fc='white',ec='none',alpha=.83),zorder=6)
# title and contextual notes
fig.text(.055,.94,'Washington · 2024 PM₂.₅ monitoring values',fontsize=21,weight='bold',color='#20313a')
fig.text(.057,.902,'Annual mean at recorded monitoring locations  |  μg/m³  |  22 sites',fontsize=11.5,color='#53636c')
# Colorbar positioned in right column below detail panel
cax=fig.add_axes([.755,.17,.19,.026])
cb=fig.colorbar(ScalarMappable(norm=norm,cmap=cmap),cax=cax,orientation='horizontal')
cb.set_label('Annual mean PM₂.₅ (μg/m³)',fontsize=9,labelpad=5)
cb.set_ticks([4,5,6,7,8]);cb.ax.tick_params(labelsize=8,length=2)
fig.text(.74,.115,'Each dot is a monitor; county outlines provide geographic context.\nNo values are interpolated between sites.',fontsize=9,color='#53636c',va='top',linespacing=1.45)
fig.text(.055,.052,'Source: supplied daily PM₂.₅ monitoring file. Site values average within-day POC records, then average observed days (2024).',fontsize=8.5,color='#53636c')
fig.text(.055,.031,'Coverage varies by site; see mapped_site_values.csv for observation counts and method notes.',fontsize=8.5,color='#53636c')
plt.savefig(os.path.join(work,'wa_monitor_map.png'),dpi=220,bbox_inches='tight',facecolor='white')
plt.close(fig)
print('sites',len(site),'csv',os.path.getsize(os.path.join(work,'mapped_site_values.csv')),'png',os.path.getsize(os.path.join(work,'wa_monitor_map.png')))
print(site[['site_id','county_name','annual_mean_pm25','observed_days','record_count']].to_string(index=False))