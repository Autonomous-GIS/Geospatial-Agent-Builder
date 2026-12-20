import os,json
import pandas as pd, geopandas as gpd, matplotlib.pyplot as plt
from shapely.geometry import shape
from pyproj import Transformer
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
work=os.environ['AGENT_WORKSPACE'];data=os.environ['AGENT_DATA_DIR']
s=pd.read_csv(os.path.join(work,'mapped_site_values.csv'))
j=json.load(open(os.path.join(data,'counties.geojson')));fs=[f for f in j['features'] if f['properties'].get('STATEFP')=='53']
wa=gpd.GeoDataFrame([f['properties'] for f in fs],geometry=[shape(f['geometry']) for f in fs],crs='EPSG:4326').to_crs('EPSG:5070')
t=Transformer.from_crs('EPSG:4326','EPSG:5070',always_xy=True);s['x'],s['y']=t.transform(s.longitude.to_numpy(),s.latitude.to_numpy())
fig=plt.figure(figsize=(16,10),facecolor='white');ax=fig.add_axes([.045,.14,.65,.72]);wa.plot(ax=ax,facecolor='#f3f5f6',edgecolor='#aab5bc',linewidth=.55,zorder=1)
norm=Normalize(3.5,8.5,clip=True);cmap=plt.get_cmap('viridis')
ax.scatter(s.x,s.y,c=s.annual_mean_pm25,cmap=cmap,norm=norm,s=76,edgecolors='white',linewidths=1,zorder=4)
ax.set_xlim(wa.total_bounds[0]-22000,wa.total_bounds[2]+22000);ax.set_ylim(wa.total_bounds[1]-18000,wa.total_bounds[3]+18000);ax.set_aspect('equal');ax.axis('off')
ax2=fig.add_axes([.73,.27,.245,.48]);wa.plot(ax=ax2,facecolor='#f3f5f6',edgecolor='#aab5bc',linewidth=.65,zorder=1)
xx,yy=t.transform([-123.10,-121.82],[46.85,48.05]);ax2.set_xlim(min(xx),max(xx));ax2.set_ylim(min(yy),max(yy));ax2.set_aspect('equal');ax2.set_facecolor('white')
ax2.scatter(s.x,s.y,c=s.annual_mean_pm25,cmap=cmap,norm=norm,s=104,edgecolors='white',linewidths=1.1,zorder=4)
puget=s[s.longitude.between(-123.10,-121.82)&s.latitude.between(46.85,48.05)]
offsets={'53-033-0030':(22,22),'53-033-0057':(-36,22),'53-033-0069':(28,-22),'53-033-0080':(-38,-22),'53-035-0007':(-28,-12),'53-053-0024':(-39,22),'53-053-0029':(27,-20),'53-053-0031':(30,18),'53-061-0022':(8,11),'53-061-1007':(8,-13),'53-061-0020':(-24,11),'53-011-0024':(7,8)}
for _,r in puget.iterrows():
 dx,dy=offsets.get(r.site_id,(8,8))
 ax2.annotate(f'{r.annual_mean_pm25:.1f}',(r.x,r.y),xytext=(dx,dy),textcoords='offset points',fontsize=7.5,color='#17232b',bbox=dict(boxstyle='round,pad=.18',fc='white',ec='none',alpha=.92),zorder=6,arrowprops=dict(arrowstyle='-',lw=.5,color='#69777f',shrinkA=1,shrinkB=3))
ax2.set_title('Puget Sound detail · labels = site mean',fontsize=10,pad=7,weight='bold',color='#24333b');ax2.set_xticks([]);ax2.set_yticks([]);ax2.set_xlabel('');ax2.set_ylabel('')
for sp in ax2.spines.values():sp.set_color('#b6c0c6');sp.set_linewidth(.8)
for _,r in s[~s.site_id.isin(puget.site_id)].iterrows():
 ax.annotate(f'{r.annual_mean_pm25:.1f}',(r.x,r.y),xytext=(5,5),textcoords='offset points',fontsize=8,color='#17232b',bbox=dict(boxstyle='round,pad=.15',fc='white',ec='none',alpha=.83),zorder=6)
fig.text(.055,.94,'Washington · 2024 PM₂.₅ monitoring values',fontsize=21,weight='bold',color='#20313a')
fig.text(.057,.902,f'Annual mean at recorded monitoring locations  |  μg/m³  |  {len(s)} sites',fontsize=11.5,color='#53636c')
cax=fig.add_axes([.755,.17,.19,.026]);cb=fig.colorbar(ScalarMappable(norm=norm,cmap=cmap),cax=cax,orientation='horizontal');cb.set_label('Annual mean PM₂.₅ (μg/m³)',fontsize=9,labelpad=5);cb.set_ticks([4,5,6,7,8]);cb.ax.tick_params(labelsize=8,length=2)
fig.text(.74,.115,'Each dot is a monitor; county outlines provide geographic context.\nNo values are interpolated between sites.',fontsize=9,color='#53636c',va='top',linespacing=1.45)
fig.text(.055,.052,'Source: supplied daily PM₂.₅ monitoring file. Site values average within-day POC records, then average observed days (2024).',fontsize=8.5,color='#53636c')
fig.text(.055,.031,'Coverage varies by site; see mapped_site_values.csv for observation counts and method notes.',fontsize=8.5,color='#53636c')
plt.savefig(os.path.join(work,'wa_monitor_map.png'),dpi=220,bbox_inches='tight',facecolor='white');plt.close(fig)
# methods notes
md='''# Map methods: Washington 2024 PM₂.₅ monitoring values

## Inputs and scope
- `pm25_daily.csv`: supplied daily monitoring records. Filtered to `state_fips = 53` and `date_local` in calendar year 2024; records without a numeric daily mean or usable site coordinates/identifiers were excluded.
- `counties.geojson`: supplied county polygons. Used for Washington county outlines and county names; filtered on `STATEFP = 53`.
- The source unit is `Micrograms/cubic meter (LC)`, reported here as μg/m³. All available `sample_duration` categories in the filtered records were retained (1 HOUR, 24-HR BLK AVG, 24 HOUR).

## Site value calculation
A mapped site is a unique state/county/site number and coordinate combination. Where multiple parameter-occurrence codes (POCs) report for the same site on the same local date, their recorded `pm25_daily_mean` values are averaged to one site-day value. The annual site statistic is the arithmetic mean of these observed site-day values over 2024. Each observed date has equal weight; missing dates are not imputed. Reported values, including any negative daily values, were not clipped or otherwise adjusted. This yields 22 mapped sites.

`mapped_site_values.csv` contains one row per site. `annual_mean_pm25` is rounded to three decimals; `observed_days` counts dates represented after within-day POC averaging; `record_count` counts source rows used; `poc_values` and `duration_types` summarize source channels/durations. First/last observed dates describe the available 2024 record window, not necessarily continuous coverage. County/site codes and coordinates are retained for linkage and mapping.

## Map design
- Point color encodes annual mean using a continuous viridis scale from 3.5 to 8.5 μg/m³ (values outside the range would be color-clipped; the 22 site means fall within it). The statewide map labels sites to one decimal; a Puget Sound detail panel makes the dense west-side cluster easier to distinguish.
- County outlines are context only; values are located at monitoring points. There is **no interpolation** and no county-level estimate or population weighting.
- Geometries and point coordinates were transformed from longitude/latitude to **NAD83 / Conus Albers (EPSG:5070)** for display. County boundaries are from the supplied GeoJSON.

## Interpretation caveat
These are descriptive averages of available recorded site-day measurements, not a complete spatial surface or a regulatory attainment determination. Temporal coverage varies: most sites have roughly 350–366 observed days, while some have substantially fewer (for example, one site has 77). Sites with different coverage may not represent identical temporal samples; consult `observed_days` and `record_count` when comparing locations.
'''
open(os.path.join(work,'map_methods.md'),'w').write(md)
print('written',[(n,os.path.getsize(os.path.join(work,n))) for n in ['wa_monitor_map.png','mapped_site_values.csv','map_methods.md']])