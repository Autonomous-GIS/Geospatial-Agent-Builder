import os, warnings, json, math
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib import patheffects
from pyproj import Geod
from shapely.ops import unary_union
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
g=gpd.read_file(D/'park_property_area_nta.gpkg')
d=gpd.read_file(D/'park_space_draft_map.gpkg')
# Lock data and join checks before making a cartographic artifact.
assert len(g)==201 and g.nta2020.is_unique and g.nta2020.notna().all()
assert set(g.boroname)=={'Brooklyn','Queens','Bronx'}
assert g[['park_property_m2','park_property_fraction']].notna().all().all()
assert (g.park_property_m2>=0).all() and g.park_property_fraction.between(0,1).all()
check=g[['nta2020','park_property_m2']].merge(d,on='nta2020',how='outer',indicator=True)
assert (check._merge=='both').all() and np.allclose(check.park_property_m2,check.mapped_park_area)
# Build bins from mapped proportion, shared across all boroughs.
thresholds=[0, .02, .05, .10, .25, .50, 1.000000001]
labels=['0%','>0–2%','>2–5%','>5–10%','>10–25%','>25–50%','>50–100%']
def assign(x):
    if x == 0: return labels[0]
    ix=np.searchsorted(thresholds[1:],x,side='left')+1
    return labels[min(ix,len(labels)-1)]
g['park_property_share_pct']=100*g.park_property_fraction
g['coverage_class']=g.park_property_fraction.map(assign)
g['coverage_class_order']=g.coverage_class.map({v:i for i,v in enumerate(labels)}).astype('int64')
counts=g.coverage_class.value_counts().reindex(labels,fill_value=0)
# Use projected CRS for cartographic geometry. EPSG:2263 is a local New York projected CRS.
gm=g.to_crs('EPSG:2263')
assert gm.crs.to_epsg()==2263 and gm.geometry.is_valid.all()
# Seven ordered lightness classes (low pale, high dark); boundaries always shared.
colors=['#ffffd9','#edf8b1','#c7e9b4','#7fcdbb','#41b6c4','#2c7fb8','#253494']
colordict=dict(zip(labels,colors))
# Borough area-weighted aggregate: total mapped property area / total NTA polygon area.
geod=Geod(ellps='WGS84')
summary=[]
for b, s in g.groupby('boroname'):
    geom_m2=np.array([abs(geod.geometry_area_perimeter(x)[0]) for x in s.geometry])
    totalpark=float(s.park_property_m2.sum()); totalnta=float(geom_m2.sum())
    summary.append({'borough':b,'nta_count':len(s),'mapped_park_property_m2':totalpark,'total_nta_polygon_m2_geodesic':totalnta,'area_weighted_coverage_pct':100*totalpark/totalnta,'median_nta_coverage_pct':100*float(s.park_property_fraction.median()),'zero_nta_count':int((s.park_property_fraction==0).sum()),'over_50pct_nta_count':int((s.park_property_fraction>.5).sum())})
sumdf=pd.DataFrame(summary).set_index('borough').loc[['Bronx','Queens','Brooklyn']].reset_index()
sumdf.to_csv(W/'park_property_coverage_borough_summary.csv',index=False)
# Save a reproducible, attributed data layer in projected CRS.
gm.to_file(W/'park_property_coverage_final.gpkg',layer='nta_coverage',driver='GPKG')
# Set figures.
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10})
fig=plt.figure(figsize=(12.2,9.0),facecolor='white')
ax=fig.add_axes([.055,.145,.625,.77])
# Draw classes individually for stable categorical styling.
for lab in labels:
    subset=gm[gm.coverage_class==lab]
    if len(subset): subset.plot(ax=ax,color=colordict[lab],edgecolor='#ffffff',linewidth=.38,zorder=2)
# Borough outlines are dissolved only for the boundary overlay, not the thematic attribute.
for borough, sub in gm.groupby('boroname'):
    boundary=unary_union(list(sub.geometry))
    gpd.GeoSeries([boundary],crs=gm.crs).boundary.plot(ax=ax,color='#374151',linewidth=1.05,zorder=3)
# Borough names located inside their own area; halo maintains legibility without masking pattern.
diss=gm.dissolve(by='boroname')
for b in ['Bronx','Queens','Brooklyn']:
    pt=diss.loc[b].geometry.representative_point()
    txt=ax.text(pt.x,pt.y,b.upper(),ha='center',va='center',fontsize=9,fontweight='bold',color='#263238',alpha=.9,zorder=4)
    txt.set_path_effects([patheffects.withStroke(linewidth=2.8,foreground='white',alpha=.85)])
# Extent and axes.
minx,miny,maxx,maxy=gm.total_bounds
padx=(maxx-minx)*.045; pady=(maxy-miny)*.035
ax.set_xlim(minx-padx,maxx+padx); ax.set_ylim(miny-pady,maxy+pady)
ax.set_aspect('equal'); ax.set_axis_off()
# Title and subhead.
fig.text(.055,.958,'Park-property coverage varies sharply by neighborhood',fontsize=19,fontweight='bold',ha='left',va='top',color='#17212b')
fig.text(.055,.925,'Brooklyn • Queens • Bronx | 2020 Neighborhood Tabulation Areas (NTAs)',fontsize=11.5,ha='left',va='top',color='#43515c')
# Side panel: explicit measure, fixed common legend, summaries.
rx=.715
fig.text(rx,.855,'WHAT THE MAP SHOWS',fontsize=9,fontweight='bold',color='#43515c',ha='left')
fig.text(rx,.826,'Mapped park-property area as a\nshare of each NTA polygon area.',fontsize=11,ha='left',va='top',color='#17212b',linespacing=1.35)
fig.text(rx,.757,'NTA share',fontsize=10,fontweight='bold',ha='left',color='#17212b')
# legend with counts to aid class reading
for i,(lab,n) in enumerate(zip(labels,counts.values)):
    y=.724-i*.043
    fig.patches.append(plt.Rectangle((rx,y-.012),.027,.022,transform=fig.transFigure,facecolor=colordict[lab],edgecolor='#82909b',linewidth=.35))
    fig.text(rx+.038,y,lab,fontsize=9.4,ha='left',va='center',color='#263238')
    fig.text(.963,y,f'{int(n)}',fontsize=9.1,ha='right',va='center',color='#5b6872')
fig.text(.963,.741,'NTAs',fontsize=7.5,ha='right',va='bottom',color='#687681')
# Borough aggregate summaries, calculated from mapped park area / geodesic polygon areas.
fig.text(rx,.402,'BOROUGH TOTALS',fontsize=9,fontweight='bold',ha='left',color='#43515c')
fig.text(rx,.375,'Area-weighted share¹',fontsize=9,ha='left',color='#5b6872')
for i,row in sumdf.iterrows():
    y=.338-i*.04
    fig.text(rx,y,row['borough'],fontsize=10.2,ha='left',va='center',color='#17212b')
    fig.text(.963,y,f"{row['area_weighted_coverage_pct']:.1f}%",fontsize=10.2,fontweight='bold',ha='right',va='center',color='#17212b')
fig.text(rx,.205,'Interpretation',fontsize=9,fontweight='bold',ha='left',color='#43515c')
fig.text(rx,.181,'A high share often marks an NTA\ndominated by a large park or island.\nIt does not measure resident access,\nquality, or provision per person.',fontsize=9,ha='left',va='top',color='#263238',linespacing=1.35)
# Explanatory source / method footer.
fig.text(.055,.105,'¹ Borough totals = sum of mapped property area ÷ sum of NTA polygon area (geodesic area). Neighborhood colors use the supplied NTA share field.',fontsize=8.5,ha='left',va='top',color='#43515c')
fig.text(.055,.076,'Source: supplied park_property_area_nta.gpkg; park-property source and observation date are not documented. Input note: property area, not confirmed accessible park space.',fontsize=8.1,ha='left',va='top',color='#43515c')
fig.text(.055,.052,'Geography: supplied 2020 NTA equivalencies. Fixed percentage classes are common across boroughs; 0% means no mapped property, not missing data. No missing park-share values in the 201 mapped NTAs.',fontsize=8.1,ha='left',va='top',color='#43515c')
fig.text(.055,.025,'Use as a mapped property-footprint comparison—not as an inventory of usable parks or an equity/accessibility measure.',fontsize=8.4,fontweight='bold',ha='left',va='bottom',color='#263238')
for ext,dpi in [('png',240),('pdf',None)]:
    p=W/f'park_property_coverage_brooklyn_queens_bronx.{ext}'
    fig.savefig(p,dpi=dpi,bbox_inches='tight',facecolor='white')
plt.close(fig)
# CSV has one row/NTA for simple review, alongside full GPKG.
cols=['nta2020','ntaname','boroname','park_property_m2','park_property_fraction','park_property_share_pct','coverage_class','coverage_class_order']
g[cols].to_csv(W/'park_property_coverage_nta_values.csv',index=False)
print('class counts',counts.to_dict())
print(sumdf.to_string(index=False))
print('artifacts',[(p.name,p.stat().st_size) for p in W.glob('park_property_coverage_*')])