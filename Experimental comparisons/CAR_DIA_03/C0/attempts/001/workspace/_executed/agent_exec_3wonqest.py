import os, textwrap
W=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Create an open-hospital map and facility-level location-group CSV for Harris County, TX.

Inputs: hospitals.csv and counties.geojson in AGENT_DATA_DIR.
Outputs: map.png, map_data.csv in AGENT_WORKSPACE.
Location groups are exact matches of the source latitude/longitude (no arbitrary
proximity threshold); no coordinates are displaced. Uses local projected CRS for plotting.
"""
from pathlib import Path
import os, json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform as geom_transform

DATA = Path(os.environ.get('AGENT_DATA_DIR', '/tmp/gis_run_afy8fysy/input'))
OUT = Path(os.environ.get('AGENT_WORKSPACE', '.'))
OUT.mkdir(parents=True, exist_ok=True)

# Select by state and county FIPS, not county name alone.
all_facilities = pd.read_csv(DATA / 'hospitals.csv')
open_hospitals = all_facilities.loc[
    all_facilities['state'].eq('TX')
    & all_facilities['county_fips'].eq(48201)
    & all_facilities['status'].astype(str).str.upper().eq('OPEN')
].copy()
if open_hospitals.empty:
    raise ValueError('No OPEN records found for Harris County, Texas (FIPS 48201).')

# Exact coordinate identity provides a defensible mapped-location group without
# merging nearby but separately geocoded facilities. IDs are stable for these inputs.
coords = ['latitude', 'longitude']
if open_hospitals[coords].isna().any().any():
    raise ValueError('OPEN records include missing coordinates; inspect before mapping.')
locs = (open_hospitals.groupby(coords, as_index=False, sort=True)
        .size().rename(columns={'size':'facilities_at_location'}))
locs = locs.sort_values(['latitude','longitude']).reset_index(drop=True)
locs['location_group_id'] = [f' H{i:03d}'.strip() for i in range(1, len(locs)+1)]
open_hospitals = open_hospitals.merge(locs, on=coords, how='left', validate='many_to_one')

# Nearest-neighbor separation is useful for interpreting visually dense points;
# it is descriptive only and does not determine group membership.
latlon = np.radians(open_hospitals[coords].to_numpy(dtype=float))
if len(open_hospitals) > 1:
    dlat = latlon[:, None, 0] - latlon[None, :, 0]
    dlon = latlon[:, None, 1] - latlon[None, :, 1]
    hav = np.sin(dlat/2)**2 + np.cos(latlon[:,None,0])*np.cos(latlon[None,:,0])*np.sin(dlon/2)**2
    distances = 2 * 6371008.8 * np.arcsin(np.sqrt(np.clip(hav, 0, 1)))
    np.fill_diagonal(distances, np.inf)
    open_hospitals['nearest_open_facility_m'] = distances.min(axis=1).round(1)
else:
    open_hospitals['nearest_open_facility_m'] = np.nan

# CSV contains one row per recorded OPEN facility; group IDs/counts are repeated
# for every facility in a shared exact-coordinate group.
base_cols = list(all_facilities.columns)
extra_cols = ['location_group_id', 'facilities_at_location', 'nearest_open_facility_m']
open_hospitals[base_cols + extra_cols].sort_values(
    ['location_group_id','hospital_id']
).to_csv(OUT / 'map_data.csv', index=False, float_format='%.6f')

# Read the local county geometry and project to UTM 15N for distance-faithful map layout.
with open(DATA / 'counties.geojson', encoding='utf-8') as f:
    counties = json.load(f)
feature = next((ft for ft in counties['features']
                if str(ft.get('properties', {}).get('GEOID')) == '48201'), None)
if feature is None:
    raise ValueError('Harris County boundary GEOID 48201 not found in counties.geojson.')
county_ll = shape(feature['geometry'])
project = Transformer.from_crs('EPSG:4326', 'EPSG:26915', always_xy=True).transform
county = geom_transform(project, county_ll)
xy = np.array([project(lon, lat) for lat, lon in open_hospitals[coords].to_numpy()])

# Confirm all facilities are contained by/on the selected county boundary.
from shapely.geometry import Point
outside = [i for i, (x,y) in enumerate(xy) if not county.buffer(150).covers(Point(x,y))]
if outside:
    raise ValueError(f'{len(outside)} mapped points fall outside Harris County boundary.')

plt.rcParams.update({'font.family':'DejaVu Sans', 'font.size':9})
fig = plt.figure(figsize=(13.2, 9.2), facecolor='#f7f8fa')
fig.text(.055, .955, 'HARRIS COUNTY  /  TEXAS', fontsize=10, weight='bold', color='#287c87')
fig.text(.055, .914, 'Recorded OPEN hospitals', fontsize=25, weight='bold', color='#172b3a')
shared_groups = int((locs['facilities_at_location'] > 1).sum())
fig.text(.057, .875,
         f"{len(open_hospitals)} facilities  •  {len(locs)} mapped locations  •  {shared_groups} shared-coordinate groups",
         fontsize=11, color='#536674')

# Main county map.
ax = fig.add_axes([.045,.12,.59,.72])
ax.set_facecolor('#edf2f3')
# Plot polygon exterior and any interior rings (water holes) as a quiet base.
polys = list(county.geoms) if county.geom_type == 'MultiPolygon' else [county]
for poly in polys:
    x,y = poly.exterior.xy
    ax.fill(x,y,facecolor='#fffefa',edgecolor='#71828b',linewidth=1.05,zorder=1)
    for ring in poly.interiors:
        rx,ry=ring.xy
        ax.fill(rx,ry,facecolor='#edf2f3',edgecolor='none',zorder=1)

# Plot one circle per exact coordinate group; area scales with the number of records.
# Label only multi-record groups, if any. Source coordinates are never jittered.
for _, group in open_hospitals.groupby('location_group_id', sort=True):
    inds = group.index.to_numpy()
    # xy is aligned to original filtered frame index order, reset for direct lookup below
    # use merged frame positional index via a deterministic coordinate lookup
    lon, lat = float(group.iloc[0]['longitude']), float(group.iloc[0]['latitude'])
    px, py = project(lon, lat)
    n = int(group.iloc[0]['facilities_at_location'])
    ax.scatter([px],[py],s=25 + 10*(n-1), marker='o', facecolor='#087e8b',
               edgecolor='white', linewidth=.65, zorder=4)
    if n > 1:
        ax.annotate(str(n),(px,py),xytext=(5,5),textcoords='offset points',
                    fontsize=8,weight='bold',color='#172b3a',zorder=6)
minx,miny,maxx,maxy=county.bounds
padx=(maxx-minx)*.045; pady=(maxy-miny)*.045
ax.set_xlim(minx-padx,maxx+padx); ax.set_ylim(miny-pady,maxy+pady)
ax.set_aspect('equal', adjustable='box')
ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values(): sp.set_visible(False)
ax.text(.025,.03,'HARRIS COUNTY',transform=ax.transAxes,fontsize=8,weight='bold',color='#82919a')
# North arrow.
ax.annotate('N', xy=(.94,.94), xytext=(.94,.86), xycoords='axes fraction',
            textcoords='axes fraction', ha='center', va='center', fontsize=9,
            weight='bold', color='#263b48', arrowprops=dict(arrowstyle='-|>',color='#263b48',lw=1.2))
# 10 km scale bar (coordinates in meters).
bar=10000
bx=minx+padx*.7; by=miny+pady*.75
ax.plot([bx,bx+bar],[by,by],color='#304652',lw=2.3,zorder=5)
ax.plot([bx,bx],[by-350,by+350],color='#304652',lw=1,zorder=5)
ax.plot([bx+bar,bx+bar],[by-350,by+350],color='#304652',lw=1,zorder=5)
ax.text(bx+bar/2,by+900,'10 km',ha='center',va='bottom',fontsize=8,color='#304652')

# Houston-area zoom inset provides legibility for the dense central cluster.
ins = fig.add_axes([.665,.495,.30,.345])
ins.set_facecolor('#edf2f3')
for poly in polys:
    x,y=poly.exterior.xy
    ins.fill(x,y,facecolor='#fffefa',edgecolor='#a0adb3',linewidth=.55,zorder=1)
# Geographic inset bounds centered on central Houston.
ix0,iy0=project(-95.57,29.63); ix1,iy1=project(-95.27,29.94)
ins.set_xlim(ix0,ix1); ins.set_ylim(iy0,iy1); ins.set_aspect('equal',adjustable='box')
for _, group in open_hospitals.groupby('location_group_id', sort=True):
    lon,lat=float(group.iloc[0]['longitude']),float(group.iloc[0]['latitude'])
    px,py=project(lon,lat); n=int(group.iloc[0]['facilities_at_location'])
    ins.scatter([px],[py],s=17+7*(n-1),marker='o',facecolor='#087e8b',edgecolor='white',linewidth=.5,zorder=4)
    if n>1: ins.annotate(str(n),(px,py),xytext=(3,3),textcoords='offset points',fontsize=7,weight='bold')
ins.set_xticks([]); ins.set_yticks([])
for sp in ins.spines.values():
    sp.set_edgecolor('#526974'); sp.set_linewidth(1.0)
ins.set_title('CENTRAL HOUSTON  /  DETAIL',loc='left',fontsize=9,weight='bold',color='#263b48',pad=6)

# Compact interpretation panel.
panel=fig.add_axes([.665,.175,.30,.255]); panel.axis('off')
panel.add_patch(Rectangle((0,0),1,1,transform=panel.transAxes,facecolor='white',edgecolor='#d8e0e3',lw=1))
panel.text(.06,.86,'LOCATION ACCOUNTING',transform=panel.transAxes,fontsize=9,weight='bold',color='#287c87')
panel.scatter([.10],[.68],transform=panel.transAxes,s=36,facecolor='#087e8b',edgecolor='white',linewidth=.6)
panel.text(.18,.68,'One exact mapped coordinate group',transform=panel.transAxes,va='center',fontsize=9,color='#263b48')
panel.text(.06,.48,f'{len(open_hospitals)} open facility records',transform=panel.transAxes,fontsize=12,weight='bold',color='#172b3a')
panel.text(.06,.32,f'{len(locs)} unique coordinate groups',transform=panel.transAxes,fontsize=10,color='#263b48')
if shared_groups:
    panel.text(.06,.17,f'{shared_groups} groups contain multiple facilities; numeral labels show count.',transform=panel.transAxes,fontsize=8,color='#536674',wrap=True)
else:
    panel.text(.06,.14,'No OPEN records share identical source coordinates. Nearby points remain separate; no jitter.',transform=panel.transAxes,fontsize=8,color='#536674',wrap=True)

fig.text(.055,.065,'Source: supplied hospitals.csv (status recorded as OPEN) and counties.geojson (Harris County, GEOID 48201).',fontsize=8,color='#61717a')
fig.text(.055,.043,'Location groups use exact source latitude/longitude equality; nearby facilities are not merged. See map_data.csv for facility IDs and coordinates.',fontsize=8,color='#61717a')
fig.savefig(OUT/'map.png',dpi=230,facecolor=fig.get_facecolor(),bbox_inches='tight')
plt.close(fig)
print(f"Wrote map.png and map_data.csv: {len(open_hospitals)} OPEN facilities, {len(locs)} exact-coordinate groups, {shared_groups} shared groups.")
'''
open(W+'/analysis.py','w').write(script)
print('wrote',len(script))