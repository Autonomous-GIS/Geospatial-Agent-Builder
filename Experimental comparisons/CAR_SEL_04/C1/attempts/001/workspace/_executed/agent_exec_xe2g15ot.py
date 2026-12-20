import os
ws=os.environ['AGENT_WORKSPACE']
script=r"""#!/usr/bin/env python3
# Reproducible Centre County reference map and mapped feature counts.
from pathlib import Path
import os
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

DATA=Path(os.environ.get('AGENT_DATA_DIR','input'))
OUT=Path(os.environ.get('AGENT_WORKSPACE','.')); OUT.mkdir(parents=True,exist_ok=True)
GEOID='42027'  # Centre County, PA
CRS='EPSG:32618'  # UTM zone 18N

# Attribute filter limits the potentially large statewide roads layer.
roads=gpd.read_file(DATA/'roads_pa.gpkg',where=f"county_geoid = '{GEOID}'")
counties=gpd.read_file(DATA/'counties.geojson')
county=counties.loc[counties.GEOID.astype(str)==GEOID].copy()
if county.empty: raise ValueError('Centre County GEOID 42027 missing')
if roads.crs is None or counties.crs is None: raise ValueError('Missing source CRS')
roads['MTFCC']=roads.MTFCC.astype('string')
major=roads.loc[roads.MTFCC.isin(['S1100','S1200'])].copy()
local=roads.loc[roads.MTFCC.eq('S1400')].copy()

h=pd.read_csv(DATA/'hospitals.csv')
h['county_fips']=pd.to_numeric(h.county_fips,errors='coerce')
h['status_norm']=h.status.astype('string').str.strip().str.upper()
h=h.loc[(h.county_fips==42027)&(h.status_norm=='OPEN')].copy()
h['latitude']=pd.to_numeric(h.latitude,errors='coerce'); h['longitude']=pd.to_numeric(h.longitude,errors='coerce')
h=h.dropna(subset=['latitude','longitude'])
hospital=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs='EPSG:4326')

county_p=county.to_crs(CRS); context_p=counties.to_crs(CRS)
major_p=major.to_crs(CRS); local_p=local.to_crs(CRS); hosp_p=hospital.to_crs(CRS)

primary=int((major.MTFCC=='S1100').sum()); secondary=int((major.MTFCC=='S1200').sum())
summary=pd.DataFrame([
 {'feature_category':'Major roads','mtfcc_included':'S1100; S1200','mapped_feature_count':len(major),'definition':'Primary (S1100) and secondary (S1200) road feature records'},
 {'feature_category':'Local roads','mtfcc_included':'S1400','mapped_feature_count':len(local),'definition':'Local road feature records'},
 {'feature_category':'Recorded OPEN hospitals','mtfcc_included':'Not applicable','mapped_feature_count':len(hosp_p),'definition':'Hospital CSV records in county FIPS 42027, status OPEN, with valid coordinates'},
])
summary.to_csv(OUT/'map_data.csv',index=False)

fig=plt.figure(figsize=(11,9),facecolor='#fbfaf7')
ax=fig.add_axes([0.055,0.085,0.77,0.80]); ax.set_facecolor('#f2f5f3')
context_p.plot(ax=ax,color='#f2f0e8',edgecolor='#d5d2c9',linewidth=.55,zorder=0)
county_p.plot(ax=ax,color='#e8eee7',edgecolor='#546b62',linewidth=1.45,zorder=1)
local_p.plot(ax=ax,color='#89968e',linewidth=.33,alpha=.80,zorder=2)
major_p.plot(ax=ax,color='#c56b32',linewidth=1.05,alpha=.95,zorder=3)
if len(hosp_p): hosp_p.plot(ax=ax,color='#174f72',edgecolor='white',linewidth=1,markersize=62,zorder=5)
for i,(_,r) in enumerate(hosp_p.iterrows()):
    nm=str(r.get('name','Hospital')); typ=str(r.get('type','')).replace('_',' ').title()
    label=nm if not typ or typ=='Nan' else f'{nm}\n{typ}'
    dx,dy=[(9,9),(10,-24),(-10,11),(10,12)][i%4]
    ax.annotate(label,(r.geometry.x,r.geometry.y),xytext=(dx,dy),textcoords='offset points',
      fontsize=7.3,color='#163b50',ha='left' if dx>0 else 'right',va='bottom',
      bbox=dict(boxstyle='round,pad=.22',fc='#fbfaf7',ec='none',alpha=.88),zorder=6)

xmin,ymin,xmax,ymax=county_p.total_bounds
padx,pady=(xmax-xmin)*.075,(ymax-ymin)*.075
ax.set_xlim(xmin-padx,xmax+padx); ax.set_ylim(ymin-pady,ymax+pady); ax.set_aspect('equal'); ax.set_axis_off()
fig.text(.06,.955,'CENTRE COUNTY  |  PENNSYLVANIA',fontsize=17,weight='bold',color='#203b35')
fig.text(.06,.922,'Recorded OPEN hospitals and major & local roads',fontsize=10.5,color='#4e625a')
handles=[Line2D([0],[0],color='#c56b32',lw=2.2,label=f'Major roads  ({len(major):,})'),
 Line2D([0],[0],color='#89968e',lw=1.2,label=f'Local roads  ({len(local):,})'),
 Line2D([0],[0],marker='o',color='none',markerfacecolor='#174f72',markeredgecolor='white',markersize=9,label=f'Recorded OPEN hospitals  ({len(hosp_p):,})')]
leg=ax.legend(handles=handles,loc='lower left',frameon=True,facecolor='#fbfaf7',edgecolor='#d6d8d3',framealpha=.97,fontsize=8.2,title='Mapped features',title_fontsize=9); leg.set_zorder(10)
# Scale bar in local projected metres.
bar=10000.; sx=xmin+.045*(xmax-xmin); sy=ymin+.055*(ymax-ymin)
ax.plot([sx,sx+bar],[sy,sy],color='#263b35',lw=2.2,zorder=8)
for xx in (sx,sx+bar): ax.plot([xx,xx],[sy-350,sy+350],color='#263b35',lw=1.2,zorder=8)
ax.text(sx+bar/2,sy+800,'10 km',ha='center',va='bottom',fontsize=7.5,color='#263b35',zorder=8)
fig.text(.06,.035,'Road counts are selected source feature records (MTFCC S1100/S1200 major; S1400 local).  Sources: provided roads_pa.gpkg, hospitals.csv, counties.geojson.  Projection: UTM 18N (EPSG:32618).',fontsize=7.2,color='#5e6862',wrap=True)
fig.savefig(OUT/'map.png',dpi=240,facecolor=fig.get_facecolor()); plt.close(fig)

note=[
'# Map decision note','',
'- **Purpose and extent:** Reference map for Centre County, Pennsylvania (county GEOID/FIPS 42027), with adjacent county outlines as quiet context. Only Centre County roads and qualifying hospitals are mapped.',
'- **Selection:** Hospitals are filtered to county FIPS 42027 and recorded status `OPEN` (case-insensitive); records without usable coordinates are excluded. Road categories use MTFCC: **major** = S1100 primary + S1200 secondary; **local** = S1400. Other road classes are omitted. Major count is {:,} ({:,} primary; {:,} secondary), local count is {:,}, and mapped OPEN hospital count is {:,}.'.format(len(major),primary,secondary,len(local),len(hosp_p)),
'- **Count meaning:** Counts represent selected source feature records plotted, not unique route names, road length, capacity, or independently verified active facilities. Hospital status reflects the provided CSV only.',
'- **Design/CRS:** EPSG:32618 (UTM zone 18N) is suitable for this local map and metric scale bar. Local roads are subdued, major roads emphasized, and hospitals are labeled with distinct symbols. Adjacent county polygons provide context only.',
'- **Inputs/provenance:** `roads_pa.gpkg`, `hospitals.csv`, and `counties.geojson` from supplied local inputs. No external basemap or unprovided data-date/accuracy claim is used. See `analysis.py` for reproducible filters and rendering.'
]
(OUT/'decision_note.md').write_text('\n'.join(note)+'\n',encoding='utf-8')
print(f'Wrote outputs. Counts: major={len(major)} ({primary} primary, {secondary} secondary), local={len(local)}, OPEN hospitals={len(hosp_p)}')
"""
open(OUT if False else os.path.join(ws,'analysis.py'),'w').write(script)
print('analysis.py created')