import os, pandas as pd, geopandas as gpd, numpy as np, matplotlib.pyplot as plt, json, textwrap
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch
from shapely.geometry import Point

base=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
counties=['Collin','Dallas','Denton','Ellis','Hunt','Johnson','Kaufman','Parker','Rockwall','Tarrant','Wise']
df=pd.read_csv(os.path.join(base,'hospitals.csv'))
geo=gpd.read_file(os.path.join(base,'counties.geojson'))
county_gdf=geo[(geo.STATEFP.astype(str)=='48') & geo.NAME.isin(counties)].copy()
# Spatial filter using recorded coordinates and the supplied Texas county boundaries; avoids reliance on potentially inconsistent county text.
tx=df[df.state.eq('TX')].copy()
pts=gpd.GeoDataFrame(tx, geometry=gpd.points_from_xy(tx.longitude,tx.latitude),crs='EPSG:4326')
joined=gpd.sjoin(pts,county_gdf[['NAME','GEOID','geometry']],how='inner',predicate='within')
# Retain records, restore source columns, use geometry-derived county for diagnostics.
region=joined.drop(columns=['index_right']).copy()
region['mapped_county']=region.NAME
# Transform to a Texas-centered projected CRS; projected units in meters.
crs='EPSG:3081'
cmap=county_gdf.to_crs(crs)
rmap=region.to_crs(crs)
# report metrics
print('rows',len(region),'id unique',region.hospital_id.nunique(),'statuses',region.status.value_counts().to_dict(),'mismatches',int((region.county!=region.mapped_county).sum()))
print(region.groupby('mapped_county').size().sort_values(ascending=False).to_dict())
print('bad coords',int((~np.isfinite(region.latitude)|~np.isfinite(region.longitude)).sum()),'dup IDs',region.hospital_id.duplicated().sum())
# Color palette
ink='#1C2D3A'; muted='#526677'; teal='#007F86'; closed='#C45B36'; land='#E9F0F2'; border='#FFFFFF'; county_edge='#8296A0'; bg='#F6F8F8'

# plot base map

def draw_map(ax, improved=True, mini=False):
    ax.set_facecolor(bg)
    cmap.plot(ax=ax, color=land if improved else '#F5F5F2', edgecolor=county_edge if improved else '#D7DAD8', linewidth=0.95 if improved else .35, zorder=1)
    if improved:
        # county labels at interior points, unobtrusive and subordinate to marks
        for _, row in cmap.iterrows():
            rp=row.geometry.representative_point()
            ax.text(rp.x,rp.y,row.NAME,ha='center',va='center',fontsize=7.5,color='#647781',weight='medium',zorder=2)
        for status, color, marker in [('OPEN',teal,'o'),('CLOSED',closed,'s')]:
            sub=rmap[rmap.status.eq(status)]
            ax.scatter(sub.geometry.x,sub.geometry.y,s=24 if status=='OPEN' else 35,marker=marker,
                       c=color,edgecolors='white',linewidths=.55,alpha=.9,zorder=4 if status=='OPEN' else 5)
    else:
        ax.scatter(rmap.geometry.x,rmap.geometry.y,s=15,c='#D94B43',alpha=.72,linewidths=0,zorder=3)
    # bbox fixed among panels, padded relative
    minx,miny,maxx,maxy=cmap.total_bounds
    padx=(maxx-minx)*.055; pady=(maxy-miny)*.055
    ax.set_xlim(minx-padx,maxx+padx); ax.set_ylim(miny-pady,maxy+pady)
    ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([]); ax.set_xlabel(''); ax.set_ylabel('')
    for sp in ax.spines.values():
        sp.set_color('#DCE4E7' if improved else '#DDDDDA'); sp.set_linewidth(.8)
    if improved:
        # north arrow
        ax.annotate('N',xy=(.955,.94),xytext=(.955,.865),xycoords='axes fraction',textcoords='axes fraction',
                    ha='center',va='center',fontsize=9,color=ink,weight='bold',
                    arrowprops=dict(arrowstyle='-|>',color=ink,lw=1.2,mutation_scale=11),zorder=10)
        # 10 mi scale bar (projected meters, US survey not intended; use 1609.344 m per international mile)
        length=10*1609.344
        x=minx+padx*.65; y=miny+pady*.55
        ax.plot([x,x+length],[y,y],color=ink,lw=2.1,solid_capstyle='butt',zorder=8)
        ax.plot([x,x],[y-850,y+850],color=ink,lw=1,zorder=8)
        ax.plot([x+length,x+length],[y-850,y+850],color=ink,lw=1,zorder=8)
        ax.text(x+length/2,y+1700,'10 mi',ha='center',va='bottom',fontsize=8,color=ink,zorder=8)

# Main map portrait landscape layout
fig=plt.figure(figsize=(11,10),facecolor='white')
ax=fig.add_axes([.065,.16,.87,.72])
draw_map(ax,True)
fig.text(.065,.948,'DFW METROPOLITAN COUNTIES  ·  TEXAS',fontsize=10,color=teal,weight='bold',va='top')
fig.text(.065,.912,'Recorded hospital locations',fontsize=25,color=ink,weight='bold',va='top')
fig.text(.065,.875,'178 locations  |  11 counties  |  coordinate-in-boundary selection',fontsize=11,color=muted,va='top')
legend=[Line2D([0],[0],marker='o',color='none',markerfacecolor=teal,markeredgecolor='white',markersize=8,label=f"Open ({(region.status=='OPEN').sum()})"),
        Line2D([0],[0],marker='s',color='none',markerfacecolor=closed,markeredgecolor='white',markersize=8,label=f"Closed ({(region.status=='CLOSED').sum()})")]
fig.legend(handles=legend,loc='lower left',bbox_to_anchor=(.065,.102),ncol=2,frameon=False,fontsize=10,labelcolor=ink,handletextpad=.5,columnspacing=1.7)
fig.text(.065,.064,'Point locations are as recorded; county boundary overlay is from supplied counties.geojson.',fontsize=8.5,color=muted)
fig.text(.065,.041,'Includes recorded OPEN and CLOSED facilities; map does not independently verify operation or completeness.',fontsize=8.5,color=muted)
fig.savefig(os.path.join(out,'dfw_hospitals_map.png'),dpi=220,bbox_inches='tight',facecolor='white')
plt.close(fig)

# Paired visual evaluation at identical extent and projection
fig=plt.figure(figsize=(14,7.7),facecolor='white')
fig.text(.055,.955,'MAP DESIGN REVIEW',fontsize=10,color=teal,weight='bold',va='top')
fig.text(.055,.918,'From point plot to geographic context',fontsize=21,color=ink,weight='bold',va='top')
fig.text(.055,.878,'Same 178 records, extent and projection; differences are cartographic, not in the data selection.',fontsize=10.5,color=muted,va='top')
left=fig.add_axes([.055,.245,.425,.57]); draw_map(left,False)
right=fig.add_axes([.52,.245,.425,.57]); draw_map(right,True)
fig.text(.055,.835,'INITIAL  ·  BASIC POINT PLOT',fontsize=10,color='#9A4D43',weight='bold',va='bottom')
fig.text(.52,.835,'IMPROVED  ·  COUNTY-REFERENCED MAP',fontsize=10,color=teal,weight='bold',va='bottom')
fig.text(.055,.19,'Uniform red marks; no county context, status encoding, labels, scale or orientation cue.',fontsize=9.1,color=muted,va='top',wrap=True)
fig.text(.52,.19,'County labels; teal OPEN circles / rust CLOSED squares; north arrow, 10-mile scale and caveat.',fontsize=9.1,color=muted,va='top',wrap=True)
fig.text(.055,.082,'Evaluation: the final map improves geographic orientation and distinguishes status while retaining all points. Dense urban clusters still overlap.',fontsize=9.1,color=ink,va='top')
fig.text(.055,.052,'Locations are dataset records, not a verified census of all hospitals.',fontsize=8.6,color=muted,va='top')
fig.savefig(os.path.join(out,'map_comparison.png'),dpi=200,bbox_inches='tight',facecolor='white')
plt.close(fig)
print('saved',[(f,os.path.getsize(os.path.join(out,f))) for f in ['dfw_hospitals_map.png','map_comparison.png']])