import os, pathlib, pandas as pd, geopandas as gpd, matplotlib.pyplot as plt, matplotlib.patheffects as pe
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
raw=pd.read_csv(root/'hospitals.csv')
county_layer=gpd.read_file(root/'counties.geojson')
metro=['Collin','Dallas','Denton','Ellis','Hunt','Johnson','Kaufman','Parker','Rockwall','Tarrant','Wise']
sel=raw[(raw.state=='TX') & raw.county.isin(metro)].copy()
points=gpd.GeoDataFrame(sel,geometry=gpd.points_from_xy(sel.longitude,sel.latitude),crs='EPSG:4326')
counties=county_layer[(county_layer.STATEFP.astype(str).str.zfill(2)=='48') & county_layer.NAME.isin(metro)].copy()
metric='EPSG:32614'
pts=points.to_crs(metric); poly=counties.to_crs(metric)
# spatially locate all records within metro counties, independent of source county field
join=gpd.sjoin(pts,poly[['NAME','geometry']],how='left',predicate='within')
assert len(join)==len(pts) and join.NAME.notna().all()
assert set(join.NAME).issubset(set(metro))
counts=join.groupby('NAME').size().to_dict()
# fit plot extent with 5% padding
xmin,ymin,xmax,ymax=poly.total_bounds
padx=(xmax-xmin)*.035; pady=(ymax-ymin)*.035
extent=(xmin-padx,xmax+padx,ymin-pady,ymax+pady)

def map_base(ax):
    poly.plot(ax=ax,facecolor='#f4f6f8',edgecolor='#aab4bf',linewidth=.85,zorder=1)
    ax.set_xlim(extent[0],extent[1]); ax.set_ylim(extent[2],extent[3]); ax.set_aspect('equal')
    ax.set_axis_off()

# Initial representation: uniform dots, limited annotation
fig,ax=plt.subplots(figsize=(9,8), constrained_layout=True)
map_base(ax)
pts.plot(ax=ax,color='#d94841',markersize=17,alpha=.72,edgecolor='white',linewidth=.25,zorder=3)
ax.set_title('Hospitals in the Dallas–Fort Worth area',fontsize=17,weight='bold',loc='left',pad=14)
ax.text(0,1.005,'Recorded locations • all listed status values • 11 counties',transform=ax.transAxes,fontsize=10,color='#52606d',va='bottom')
ax.text(.01,.015,'Initial view: one uniform symbol for every record; no status or county-count encoding.',transform=ax.transAxes,fontsize=9,color='#52606d',va='bottom')
fig.savefig(ws/'dfw_initial_map.png',dpi=220,bbox_inches='tight',facecolor='white'); plt.close(fig)

# Improved version: county context and count labels spatially assigned, status encoded distinctly
fig,ax=plt.subplots(figsize=(10,9), constrained_layout=True)
map_base(ax)
# OPEN and CLOSED symbol encoding; small outlines aid contrast
open_pts=pts[pts.status.eq('OPEN')]; closed_pts=pts[pts.status.eq('CLOSED')]
open_pts.plot(ax=ax,marker='o',color='#1769aa',markersize=26,alpha=.86,edgecolor='white',linewidth=.5,zorder=4)
closed_pts.plot(ax=ax,marker='X',color='#c0392b',markersize=44,alpha=.96,edgecolor='white',linewidth=.6,zorder=5)
# county label/count at representative point
for _,r in poly.iterrows():
    rp=r.geometry.representative_point(); n=counts.get(r['NAME'],0)
    label=f"{r['NAME']}\n{n} records"
    ax.text(rp.x,rp.y,label,ha='center',va='center',fontsize=8.1,color='#243341',weight='semibold',zorder=3,
            path_effects=[pe.withStroke(linewidth=2.6,foreground='white',alpha=.94)])
ax.set_title('Recorded hospital locations | Dallas–Fort Worth, Texas',fontsize=18,weight='bold',loc='left',pad=17)
ax.text(0,1.005,'11-county metropolitan scope • 178 records • 163 open, 15 closed',transform=ax.transAxes,fontsize=10.5,color='#52606d',va='bottom')
legend=[Line2D([0],[0],marker='o',linestyle='None',markerfacecolor='#1769aa',markeredgecolor='white',markersize=8,label='OPEN (163)'),
        Line2D([0],[0],marker='X',linestyle='None',markerfacecolor='#c0392b',markeredgecolor='white',markersize=9,label='CLOSED (15)')]
leg=ax.legend(handles=legend,title='Recorded status',loc='upper left',frameon=True,framealpha=.97,facecolor='white',edgecolor='#d6dde4',fontsize=9,title_fontsize=9)
# scale bar 20 miles approx in projected meters
bar_len=32186.9; x0=extent[0]+.06*(extent[1]-extent[0]); y0=extent[2]+.045*(extent[3]-extent[2])
ax.plot([x0,x0+bar_len],[y0,y0],color='#243341',lw=3,solid_capstyle='butt',zorder=10)
ax.plot([x0,x0],[y0-1200,y0+1200],color='#243341',lw=1.4,zorder=10); ax.plot([x0+bar_len,x0+bar_len],[y0-1200,y0+1200],color='#243341',lw=1.4,zorder=10)
ax.text(x0+bar_len/2,y0+2500,'20 mi',ha='center',va='bottom',fontsize=8.5,color='#243341',zorder=10,path_effects=[pe.withStroke(linewidth=2,foreground='white')])
# north arrow upper right
nx=extent[1]-.05*(extent[1]-extent[0]); ny=extent[3]-.10*(extent[3]-extent[2])
ax.annotate('N',xy=(nx,ny+12500),xytext=(nx,ny),ha='center',va='center',fontsize=10,weight='bold',color='#243341',arrowprops=dict(arrowstyle='-|>',color='#243341',lw=1.5),zorder=10)
fig.text(.01,.012,'County labels show records assigned by point-in-polygon; 3 county-field values disagree with mapped county.\nLocations are reported coordinates (EPSG:4326 transformed to UTM 14N for display); status and coverage dates are source-dependent.',fontsize=8.6,color='#52606d',va='bottom')
fig.savefig(ws/'dfw_hospitals_map.png',dpi=240,bbox_inches='tight',facecolor='white'); plt.close(fig)

# Comparison panel — scaled copies of both actual maps plus assessment strip
from PIL import Image
im1=Image.open(ws/'dfw_initial_map.png').convert('RGB'); im2=Image.open(ws/'dfw_hospitals_map.png').convert('RGB')
# create two image panels using matplotlib for consistent labeling
fig,axs=plt.subplots(1,2,figsize=(15,9),constrained_layout=True)
for ax,im,title in [(axs[0],im1,'INITIAL • uniform symbols'),(axs[1],im2,'IMPROVED • status + county context')]:
    ax.imshow(im); ax.axis('off'); ax.set_title(title,fontsize=13,weight='bold',pad=9)
fig.suptitle('Map comparison: recorded hospital locations in the DFW 11-county area',fontsize=17,weight='bold')
fig.text(.5,.005,'Improvement: explicit status legend, county-level spatial record counts, clearer hierarchy and scale context. Both views retain the same 178 records and study extent.',ha='center',fontsize=9,color='#52606d')
fig.savefig(ws/'map_comparison.png',dpi=180,bbox_inches='tight',facecolor='white'); plt.close(fig)
print('saved',[(p.name,p.stat().st_size) for p in ws.glob('*.png')])
print('counts',counts,'status',sel.status.value_counts().to_dict(),'spatial join mismatches',int((join.NAME.values != join.county.values).sum()))
