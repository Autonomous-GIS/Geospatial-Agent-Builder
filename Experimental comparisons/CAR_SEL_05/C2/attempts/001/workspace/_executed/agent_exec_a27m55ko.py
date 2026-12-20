import os, textwrap
w=os.environ['AGENT_WORKSPACE']; script=r'''#!/usr/bin/env python3
"""Arizona county mapped-road density comparison.
Inputs are read-only files in AGENT_DATA_DIR; outputs are written to AGENT_WORKSPACE.
"""
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.colors import BoundaryNorm
from pyproj import Geod

DATA = Path(os.environ['AGENT_DATA_DIR'])
OUT = Path(os.environ['AGENT_WORKSPACE'])
OUT.mkdir(parents=True, exist_ok=True)
ROAD_FILE = DATA / 'roads_az.gpkg'
COUNTY_FILE = DATA / 'counties.geojson'
POP_FILE = DATA / 'county_population.csv'

# TIGER-style MTFCC road classes retained as motor-vehicle road/access linework.
# Walkways, bike paths, and special-use lines are not treated as road supply.
ROAD_MTFCC = {'S1100','S1200','S1400','S1500','S1630','S1640','S1730','S1740','S1750','S1780'}
EXCLUDED_MTFCC = {'S1710','S1720','S1820'}
GEOD = Geod(ellps='WGS84')
MILES_PER_METER = 1 / 1609.344

# Arizona county geometries, preserving supplied Census land area (sq mi).
counties = gpd.read_file(COUNTY_FILE)
counties['GEOID'] = counties['GEOID'].astype(str).str.zfill(5)
az = counties[counties['STATEFP'].astype(str).str.zfill(2).eq('04')].copy()
if len(az) != 15:
    raise ValueError(f'Expected 15 AZ counties, found {len(az)}')
az['land_area_sqmi'] = pd.to_numeric(az['CENSUSAREA'], errors='coerce')

# Population denominator (2024). Normalize GEOID consistently.
pop = pd.read_csv(POP_FILE, dtype={'GEOID':str})
pop['GEOID'] = pop['GEOID'].str.zfill(5)
pop = pop[pop['state_name'].eq('Arizona')][['GEOID','population_2024']].copy()

# Read line features, preserve supplied county attribution, measure geodesic line length.
# Feature-level geometry_length uses the ellipsoidal WGS84 geodesic, not degrees.
roads = gpd.read_file(ROAD_FILE, layer='roads')
roads['county_geoid'] = roads['county_geoid'].astype(str).str.zfill(5)
roads['MTFCC'] = roads['MTFCC'].astype(str)
roads['length_miles'] = roads.geometry.apply(lambda geom: GEOD.geometry_length(geom) * MILES_PER_METER)
class_summary = roads.groupby('MTFCC')['length_miles'].agg(['size','sum']).sort_index()
unknown = set(roads['MTFCC'].dropna()) - ROAD_MTFCC - EXCLUDED_MTFCC
if unknown:
    raise ValueError(f'Unclassified MTFCC codes; review before analysis: {sorted(unknown)}')
road_lengths = (roads[roads['MTFCC'].isin(ROAD_MTFCC)]
                .groupby('county_geoid', as_index=False)['length_miles'].sum()
                .rename(columns={'county_geoid':'GEOID','length_miles':'mapped_road_miles'}))
excluded_lengths = (roads[roads['MTFCC'].isin(EXCLUDED_MTFCC)]
                    .groupby('county_geoid', as_index=False)['length_miles'].sum()
                    .rename(columns={'county_geoid':'GEOID','length_miles':'excluded_nonroad_miles'}))

# Build county data table; fail rather than hide missing/invalid denominators.
df = az[['GEOID','NAME','land_area_sqmi','geometry']].merge(road_lengths,on='GEOID',how='left',validate='one_to_one')
df = df.merge(excluded_lengths,on='GEOID',how='left',validate='one_to_one').merge(pop,on='GEOID',how='left',validate='one_to_one')
if df[['land_area_sqmi','population_2024','mapped_road_miles']].isna().any().any() or (df['land_area_sqmi']<=0).any() or (df['population_2024']<=0).any():
    raise ValueError('Missing or invalid county area, population, or road totals')
df['excluded_nonroad_miles'] = df['excluded_nonroad_miles'].fillna(0)
df['road_miles_per_100_land_sqmi'] = df['mapped_road_miles'] / df['land_area_sqmi'] * 100
df['road_miles_per_1000_residents'] = df['mapped_road_miles'] / df['population_2024'] * 1000
df['area_density_rank'] = df['road_miles_per_100_land_sqmi'].rank(method='min',ascending=False).astype(int)
df['population_rate_rank'] = df['road_miles_per_1000_residents'].rank(method='min',ascending=False).astype(int)
# Five equal-count quantile classes (3 counties per class); numeric values remain in CSV.
qs = np.quantile(df['road_miles_per_100_land_sqmi'], [0.2,0.4,0.6,0.8])
df['choropleth_class'] = np.searchsorted(qs,df['road_miles_per_100_land_sqmi'].to_numpy(),side='right')+1

data_cols = ['GEOID','NAME','population_2024','land_area_sqmi','mapped_road_miles',
             'road_miles_per_100_land_sqmi','road_miles_per_1000_residents',
             'area_density_rank','population_rate_rank','choropleth_class','excluded_nonroad_miles']
df[data_cols].sort_values('area_density_rank').to_csv(OUT/'map_data.csv',index=False,float_format='%.6f')

# Map in equal-area projection. Rank labels link polygons to the exact-value table.
plot = df.to_crs('EPSG:5070')
colors = plt.get_cmap('YlGnBu',5)
fig = plt.figure(figsize=(13.6,9.6),facecolor='white')
gs = fig.add_gridspec(1,2,width_ratios=[1.25,1],left=.045,right=.98,top=.87,bottom=.09,wspace=.05)
ax = fig.add_subplot(gs[0,0]); tax = fig.add_subplot(gs[0,1]); tax.axis('off')
plot.plot(column='choropleth_class',ax=ax,cmap=colors,vmin=.5,vmax=5.5,edgecolor='#f7f7f7',linewidth=1.5)
plot.boundary.plot(ax=ax,color='#42515b',linewidth=.65)
# Number labels use county representative points, guaranteed to fall within their county.
for _,r in plot.iterrows():
    pt=r.geometry.representative_point()
    ax.text(pt.x,pt.y,str(int(r.area_density_rank)),ha='center',va='center',fontsize=9.2,
            fontweight='bold',color='#17232c',
            bbox=dict(boxstyle='circle,pad=0.24',fc='white',ec='#31424c',lw=.65,alpha=.94))
ax.set_aspect('equal'); ax.set_axis_off()
ax.set_title('Arizona counties',fontsize=15,fontweight='bold',loc='left',pad=9)
# Legend labels show actual quantile boundaries; ranges are inclusive at lower boundary except first.
vals=df['road_miles_per_100_land_sqmi']
low=[vals.min()]+list(qs); high=list(qs)+[vals.max()]
handles=[]
for i,(lo,hi) in enumerate(zip(low,high),1):
    handles.append(Patch(facecolor=colors(i-1),edgecolor='none',
                         label=f'{lo:.1f}–{hi:.1f} mi / 100 sq mi'))
ax.legend(handles=handles,title='Mapped road density\n(5 county-quantile classes)',loc='lower left',
          frameon=True,framealpha=.97,fontsize=8.5,title_fontsize=9,borderpad=.7,labelspacing=.55)

# Exact values and a second meaningful denominator are tabulated alongside numbered map.
tax.text(0,1.02,'County values',transform=tax.transAxes,fontsize=15,fontweight='bold',va='bottom')
tax.text(0,0.985,'Numbers on map = density rank (1 = highest)',transform=tax.transAxes,fontsize=9.4,color='#34434c',va='top')
ranked=df.sort_values('area_density_rank')
headers=['#','County','mi / 100\nsq mi','mi / 1,000\npeople']
xs=[.035,.12,.59,.80]
y0=.925; rowh=.050
for x,h in zip(xs,headers):
    tax.text(x,y0,h,transform=tax.transAxes,fontsize=9,fontweight='bold',va='top',ha='left')
tax.plot([.03,.99],[.885,.885],transform=tax.transAxes,color='#65737c',lw=.8,clip_on=False)
for j,(_,r) in enumerate(ranked.iterrows()):
    y=.86-j*rowh
    if j%2==0:
        tax.add_patch(plt.Rectangle((.025,y-.030),.965,rowh,transform=tax.transAxes,fc='#f2f5f6',ec='none',zorder=-1))
    tax.text(xs[0],y,str(int(r.area_density_rank)),transform=tax.transAxes,fontsize=9,va='center')
    tax.text(xs[1],y,r['NAME'],transform=tax.transAxes,fontsize=9,va='center')
    tax.text(xs[2],y,f"{r.road_miles_per_100_land_sqmi:.2f}",transform=tax.transAxes,fontsize=9,va='center')
    tax.text(xs[3],y,f"{r.road_miles_per_1000_residents:.2f}",transform=tax.transAxes,fontsize=9,va='center')

tax.text(.03,.052,'Area density compares mapped physical road coverage; population rate asks a different service-provision question.',transform=tax.transAxes,fontsize=8.5,color='#34434c',wrap=True,va='bottom')
fig.suptitle('Mapped road provision is not the same as county size',x=.05,y=.965,ha='left',fontsize=19,fontweight='bold')
fig.text(.05,.925,'Arizona | geodesic mapped-road miles per 100 sq mi of county land area',fontsize=11.2,color='#34434c')
fig.text(.05,.035,'Sources: supplied county boundaries/land area, county_population.csv (2024), roads_az.gpkg. Road mileage includes selected motor-vehicle MTFCC classes; see decision note.',fontsize=8.2,color='#46545c')
fig.savefig(OUT/'map.png',dpi=220,bbox_inches='tight')
plt.close(fig)

# Compact machine-readable audit values in stdout for reproducibility.
print('counties',len(df),'included road miles',round(df.mapped_road_miles.sum(),2),'excluded MTFCC miles',round(df.excluded_nonroad_miles.sum(),2))
print('class_codes_included',','.join(sorted(ROAD_MTFCC)),'excluded',','.join(sorted(EXCLUDED_MTFCC)))
print(df[data_cols].sort_values('area_density_rank')[['NAME','mapped_road_miles','road_miles_per_100_land_sqmi','road_miles_per_1000_residents','area_density_rank','population_rate_rank']].to_string(index=False,float_format=lambda x:f'{x:.2f}'))
'''
open(os.path.join(w,'analysis.py'),'w').write(script)
print('wrote',os.path.join(w,'analysis.py'))