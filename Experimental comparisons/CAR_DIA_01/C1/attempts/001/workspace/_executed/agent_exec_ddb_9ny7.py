import os, pandas as pd, geopandas as gpd, numpy as np, matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.gridspec import GridSpec
from matplotlib.ticker import MaxNLocator

DATA=os.environ['AGENT_DATA_DIR']; OUT=os.environ['AGENT_WORKSPACE']
os.makedirs(OUT,exist_ok=True)
metro=['Collin','Dallas','Denton','Ellis','Hunt','Johnson','Kaufman','Parker','Rockwall','Tarrant','Wise']
df=pd.read_csv(os.path.join(DATA,'hospitals.csv'))
co=gpd.read_file(os.path.join(DATA,'counties.geojson'))
# County list is the standard 11-county DFW metropolitan grouping used for this map.
co=co[(co.STATEFP.astype(str)=='48') & co.NAME.isin(metro)].copy()
sel=df[(df.state.astype(str).str.upper()=='TX') & df.county.isin(metro)].copy()
sel=sel[sel.latitude.notna() & sel.longitude.notna()].copy()
pts=gpd.GeoDataFrame(sel,geometry=gpd.points_from_xy(sel.longitude,sel.latitude),crs='EPSG:4326')
co_m=co.to_crs('EPSG:32614'); pts_m=pts.to_crs('EPSG:32614')
# Point-in-polygon assignment allows geography to govern displayed county counts.
joined=gpd.sjoin(pts[['hospital_id','geometry']],co[['NAME','GEOID','geometry']],how='left',predicate='within')
assert len(joined)==len(pts)
assert joined.hospital_id.nunique()==len(pts)
counts=joined.groupby('NAME').size().reindex(metro,fill_value=0)
assert counts.sum()==len(pts)
# Visual design constants
NAVY='#18324b'; TEAL='#007f86'; CORAL='#d55e42'; PALE='#f3f5f4'; BORDER='#71808a'; INK='#243746'; MUTED='#566875'
openpts=pts_m[pts_m.status.eq('OPEN')]; closedpts=pts_m[pts_m.status.eq('CLOSED')]
# use projected county bounds plus a small margin
xmin,ymin,xmax,ymax=co_m.total_bounds
padx=(xmax-xmin)*.035; pady=(ymax-ymin)*.035

def paint_context(ax, labels=True, pointsize=19):
    co_m.plot(ax=ax,color='#f1f3ef',edgecolor=BORDER,linewidth=.9,zorder=1)
    if labels:
        for _,r in co_m.iterrows():
            p=r.geometry.representative_point()
            ax.text(p.x,p.y,r['NAME'],ha='center',va='center',fontsize=7.4,color=INK,
                    fontweight='medium',zorder=2,
                    bbox=dict(boxstyle='round,pad=.18',fc='white',ec='none',alpha=.78))
    openpts.plot(ax=ax,markersize=pointsize,color=TEAL,alpha=.82,linewidth=0,zorder=4)
    if len(closedpts):
        closedpts.plot(ax=ax,marker='X',markersize=pointsize*1.1,color=CORAL,alpha=.95,linewidth=.45,zorder=5)
    ax.set_xlim(xmin-padx,xmax+padx); ax.set_ylim(ymin-pady,ymax+pady); ax.set_aspect('equal')
    ax.set_axis_off()

# Final polished standalone map: spatial context + status symbols + county count summary.
fig=plt.figure(figsize=(12.2,8.4),facecolor='white')
fig.text(.055,.955,'HOSPITAL LOCATIONS  |  DALLAS–FORT WORTH',fontsize=18,weight='bold',color=NAVY,ha='left')
fig.text(.055,.918,'Recorded sites in the 11-county metro area  •  all status values retained',fontsize=10.2,color=MUTED,ha='left')
gs=GridSpec(1,2,figure=fig,left=.045,right=.97,top=.88,bottom=.115,width_ratios=[1.65,1],wspace=.06)
ax=fig.add_subplot(gs[0,0]); paint_context(ax,labels=True,pointsize=20)
ax.set_title('Recorded point locations',loc='left',fontsize=11,weight='bold',color=INK,pad=7)
# county count panel
barax=fig.add_subplot(gs[0,1])
order=counts.sort_values(ascending=True)
bar_colors=[TEAL]*len(order)
barax.barh(order.index,order.values,color=bar_colors,height=.67)
barax.set_xlim(0,max(order.max()+10,65)); barax.set_title('Recorded locations by county',loc='left',fontsize=11,weight='bold',color=INK,pad=7)
barax.xaxis.set_major_locator(MaxNLocator(integer=True,nbins=5))
barax.grid(axis='x',color='#dfe5e7',lw=.7); barax.set_axisbelow(True)
barax.tick_params(axis='y',labelsize=8.5,length=0,pad=5); barax.tick_params(axis='x',labelsize=8,colors=MUTED)
for s in barax.spines.values(): s.set_visible(False)
barax.set_xlabel('Locations (count)',fontsize=8.5,color=MUTED,labelpad=5)
for y,v in enumerate(order.values): barax.text(v+1,y,str(v),va='center',fontsize=8.5,color=INK)
legend=[Line2D([0],[0],marker='o',color='none',markerfacecolor=TEAL,markeredgecolor=TEAL,markersize=7,label=f'Open ({len(openpts)})'),
        Line2D([0],[0],marker='X',color='none',markerfacecolor=CORAL,markeredgecolor=CORAL,markersize=7,label=f'Closed ({len(closedpts)})')]
fig.legend(handles=legend,loc='lower left',bbox_to_anchor=(.055,.055),frameon=False,ncol=2,fontsize=9,handletextpad=.55,columnspacing=1.6)
fig.text(.41,.065,'County totals use point-in-polygon assignment; symbols are recorded points, not a density or risk surface.',fontsize=8.2,color=MUTED,ha='left')
fig.text(.055,.027,'Source: supplied hospitals.csv and counties.geojson  |  Projection: UTM 14N (EPSG:32614)  |  County labels show geography, not hospital-name attributes.',fontsize=7.7,color=MUTED,ha='left')
fig.savefig(os.path.join(OUT,'dfw_hospitals_map.png'),dpi=220,bbox_inches='tight',facecolor='white')
plt.close(fig)

# Before/after comparison, holding the same selected records fixed.
fig=plt.figure(figsize=(15.5,8.3),facecolor='white')
fig.text(.05,.955,'MAP DESIGN REVIEW  |  SAME 178 RECORDED LOCATIONS',fontsize=17,weight='bold',color=NAVY,ha='left')
fig.text(.05,.918,'The final view adds geographic context and interpretable status / county summaries without changing the records.',fontsize=9.6,color=MUTED,ha='left')
gs=GridSpec(1,2,figure=fig,left=.045,right=.97,top=.86,bottom=.12,width_ratios=[1,1.2],wspace=.08)
ax1=fig.add_subplot(gs[0,0]);
ax1.scatter(pts.longitude,pts.latitude,s=17,c='#b5483c',alpha=.65,edgecolors='none')
ax1.set_title('INITIAL  |  basic point scatter',loc='left',fontsize=11,weight='bold',color=INK,pad=10)
ax1.set_xlabel('Longitude (degrees)'); ax1.set_ylabel('Latitude (degrees)'); ax1.grid(color='#e7eaeb',lw=.6)
ax1.spines[['top','right']].set_visible(False); ax1.tick_params(labelsize=8,colors=MUTED)
ax1.text(.02,.02,'All records share one symbol. No county boundaries or status key.',transform=ax1.transAxes,fontsize=8.4,color=MUTED,va='bottom',bbox=dict(fc='white',ec='none',alpha=.85,pad=3))
ax2=fig.add_subplot(gs[0,1]); paint_context(ax2,labels=False,pointsize=19)
# label each county with name and point-in-polygon count, positioned at interior representative point
for _,r in co_m.iterrows():
    p=r.geometry.representative_point(); n=int(counts[r['NAME']])
    ax2.text(p.x,p.y,f"{r['NAME']}  {n}",ha='center',va='center',fontsize=7.2,color=INK,zorder=6,
             bbox=dict(boxstyle='round,pad=.18',fc='white',ec='#d8dfe1',lw=.45,alpha=.91))
ax2.set_title('IMPROVED  |  county context + status + counts',loc='left',fontsize=11,weight='bold',color=INK,pad=10)
leg2=[Line2D([0],[0],marker='o',color='none',markerfacecolor=TEAL,markeredgecolor=TEAL,markersize=6,label='Open'),
      Line2D([0],[0],marker='X',color='none',markerfacecolor=CORAL,markeredgecolor=CORAL,markersize=6,label='Closed')]
ax2.legend(handles=leg2,loc='lower left',frameon=True,framealpha=.92,facecolor='white',edgecolor='none',fontsize=8)
fig.text(.05,.055,'Evaluation: both panels use identical records and extent. Improved view makes county placement and status legible; it still shows observed locations only, not access, capacity, or risk.',fontsize=8.5,color=MUTED,ha='left')
fig.savefig(os.path.join(OUT,'map_comparison.png'),dpi=220,bbox_inches='tight',facecolor='white')
plt.close(fig)
print('Saved maps; points',len(pts),'open',len(openpts),'closed',len(closedpts),'county counts',counts.to_dict())
